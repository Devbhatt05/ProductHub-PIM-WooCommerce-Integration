"""FastAPI application for ProductHub PIM."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
import httpx

# Importing config loads the project .env file before WooCommerce settings are read.
from .config import get_settings
from .database import Base, engine, get_db
from .models import Product
from .schemas import ProductIn, ProductOut, SyncResult
from .woocommerce import config as woo_config, push_product, test_connection

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ProductHub PIM API",
    version="1.0.0",
    description=(
        "A Product Information Management system with centralized product data, "
        "inventory tracking, and WooCommerce synchronization."
    ),
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def serialize(product: Product) -> dict:
    try:
        attributes = json.loads(product.attributes or "{}")
    except (TypeError, json.JSONDecodeError):
        attributes = {}
    return {
        "id": product.id,
        "name": product.name,
        "sku": product.sku,
        "description": product.description,
        "category": product.category,
        "price": Decimal(product.price),
        "stock": product.stock,
        "attributes": attributes,
        "image_url": product.image_url,
        "active": product.active,
        "woo_product_id": product.woo_product_id,
        "sync_status": product.sync_status,
        "last_synced_at": product.last_synced_at,
    }


def _sync_error_message(exc: Exception) -> str:
    if isinstance(exc, httpx.HTTPStatusError):
        status_code = exc.response.status_code
        if status_code == 401:
            return (
                "WooCommerce rejected the API credentials (401). Check that the key is "
                "active, belongs to an Administrator/Shop Manager with Read/Write access, "
                "and matches the store URL in .env."
            )
        if status_code == 403:
            return "WooCommerce denied this action (403). Check the API key permissions and user role."
        body = exc.response.text[:500]
        return f"WooCommerce returned HTTP {status_code}: {body}"
    if isinstance(exc, httpx.ConnectError) and "CERTIFICATE_VERIFY_FAILED" in str(exc):
        return (
            "Python does not trust the LocalWP SSL certificate. For local testing only, "
            "set WOOCOMMERCE_SSL_VERIFY=false in .env. For production, keep verification enabled "
            "and install a valid trusted certificate."
        )
    if isinstance(exc, httpx.ConnectError):
        return "Could not connect to the WooCommerce store. Check that LocalWP is running and the store URL is correct."
    if isinstance(exc, httpx.TimeoutException):
        return "The WooCommerce request timed out. Check that the local store is running and try again."
    return str(exc)[:700]


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "ProductHub PIM"}


@app.get("/api/config")
def get_config():
    settings = get_settings()
    return {
        "integration_mode": "live" if settings["configured"] else "demo",
        "woo_configured": settings["configured"],
        "store_url": settings["store_url"] or None,
        "ssl_verification": "enabled" if settings["verify_ssl"] else "disabled (local development only)",
    }


@app.post("/api/woocommerce/test-connection")
async def woo_test_connection():
    try:
        return await test_connection()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=_sync_error_message(exc)) from exc


@app.get("/api/products", response_model=list[ProductOut])
def list_products(
    q: str = Query(default="", max_length=200),
    category: str = Query(default="", max_length=100),
    db: Session = Depends(get_db),
):
    query = db.query(Product)
    if q:
        term = f"%{q}%"
        query = query.filter(or_(Product.name.ilike(term), Product.sku.ilike(term)))
    if category:
        query = query.filter(Product.category == category)
    return [serialize(p) for p in query.order_by(Product.id.desc()).all()]


@app.get("/api/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize(product)


@app.post("/api/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(data: ProductIn, db: Session = Depends(get_db)):
    if db.query(Product).filter(Product.sku == data.sku).first():
        raise HTTPException(status_code=409, detail="SKU already exists")
    values = data.model_dump()
    values["attributes"] = json.dumps(values["attributes"])
    product = Product(**values)
    db.add(product)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="SKU already exists") from exc
    db.refresh(product)
    return serialize(product)


@app.put("/api/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductIn, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    duplicate = db.query(Product).filter(Product.sku == data.sku, Product.id != product_id).first()
    if duplicate:
        raise HTTPException(status_code=409, detail="SKU already exists")
    values = data.model_dump()
    values["attributes"] = json.dumps(values["attributes"])
    for key, value in values.items():
        setattr(product, key, value)
    product.sync_status = "Pending sync"
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="SKU already exists") from exc
    db.refresh(product)
    return serialize(product)


@app.delete("/api/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return None


@app.get("/api/categories")
def categories(db: Session = Depends(get_db)):
    return [
        row[0]
        for row in db.query(Product.category).distinct().order_by(Product.category).all()
    ]


@app.get("/api/summary")
def summary(db: Session = Depends(get_db)):
    return {
        "total_products": db.query(func.count(Product.id)).scalar() or 0,
        "active_products": db.query(func.count(Product.id)).filter(Product.active.is_(True)).scalar() or 0,
        "low_stock": db.query(func.count(Product.id)).filter(Product.stock <= 5).scalar() or 0,
        "synced": db.query(func.count(Product.id)).filter(Product.sync_status == "Synced").scalar() or 0,
    }


@app.post("/api/products/{product_id}/sync", response_model=SyncResult)
async def sync_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        result = await push_product(product)
        if result["id"]:
            product.woo_product_id = result["id"]
        product.sync_status = "Synced" if result["mode"] == "live" else "Demo saved"
        product.last_synced_at = datetime.now(timezone.utc)
        db.commit()
        return {
            "mode": result["mode"],
            "message": result["message"],
            "woo_product_id": result["id"],
        }
    except Exception as exc:
        product.sync_status = "Sync failed"
        db.commit()
        raise HTTPException(status_code=502, detail=_sync_error_message(exc)) from exc


@app.post("/api/sync-all")
async def sync_all(db: Session = Depends(get_db)):
    products = db.query(Product).order_by(Product.id.asc()).all()
    results = []
    for product in products:
        try:
            result = await push_product(product)
            if result["id"]:
                product.woo_product_id = result["id"]
            product.sync_status = "Synced" if result["mode"] == "live" else "Demo saved"
            product.last_synced_at = datetime.now(timezone.utc)
            results.append({"sku": product.sku, "status": product.sync_status, "message": result["message"]})
        except Exception as exc:
            product.sync_status = "Sync failed"
            results.append({"sku": product.sku, "status": product.sync_status, "message": _sync_error_message(exc)})
    db.commit()
    return {"count": len(results), "results": results}
