"""WooCommerce REST API integration for ProductHub PIM."""
from __future__ import annotations

from typing import Any

import httpx

from .config import get_settings


def config() -> dict | None:
    """Return WooCommerce settings only when all required credentials are present."""
    settings = get_settings()
    return settings if settings["configured"] else None


def _products_url(settings: dict) -> str:
    return f"{settings['store_url']}/wp-json/{settings['api_version']}/products"


def _categories_url(settings: dict) -> str:
    return f"{settings['store_url']}/wp-json/{settings['api_version']}/products/categories"


def _product_attributes(attributes: Any) -> list[dict]:
    """Convert ProductHub's {name: value} attributes to WooCommerce format."""
    if not isinstance(attributes, dict):
        return []

    result = []
    for name, value in attributes.items():
        clean_name = str(name).strip()
        if not clean_name:
            continue
        values = value if isinstance(value, (list, tuple)) else [value]
        options = [str(item).strip() for item in values if item is not None and str(item).strip()]
        if options:
            result.append({
                "name": clean_name,
                "options": options,
                "visible": True,
                "variation": False,
            })
    return result


def payload(product, category_id: int | None = None) -> dict:
    """Convert a ProductHub product into a WooCommerce product payload."""
    item = {
        "name": product.name,
        "sku": product.sku,
        "description": product.description or "",
        "regular_price": str(product.price),
        "manage_stock": True,
        "stock_quantity": int(product.stock),
        "status": "publish" if product.active else "draft",
        "attributes": _product_attributes(product.attributes),
        "meta_data": [
            {"key": "_producthub_category", "value": product.category},
            {"key": "_producthub_attributes", "value": product.attributes or {}},
        ],
    }
    if category_id is not None:
        item["categories"] = [{"id": int(category_id)}]
    if product.image_url:
        item["images"] = [{"src": product.image_url}]
    return item


async def _ensure_category(client: httpx.AsyncClient, settings: dict, name: str) -> int:
    """Find a WooCommerce category by name, creating it if it does not exist."""
    category_name = (name or "Uncategorized").strip() or "Uncategorized"
    url = _categories_url(settings)
    auth = (settings["consumer_key"], settings["consumer_secret"])

    response = await client.get(url, params={"search": category_name, "per_page": 100}, auth=auth)
    response.raise_for_status()
    categories = response.json()
    for category in categories if isinstance(categories, list) else []:
        if str(category.get("name", "")).casefold() == category_name.casefold():
            return int(category["id"])

    response = await client.post(url, auth=auth, json={"name": category_name})
    if response.is_success:
        return int(response.json()["id"])

    # WooCommerce can report that a matching category already exists if two
    # requests happen at nearly the same time. Re-fetch once before failing.
    if response.status_code in (400, 409):
        retry = await client.get(url, params={"search": category_name, "per_page": 100}, auth=auth)
        retry.raise_for_status()
        for category in retry.json() if isinstance(retry.json(), list) else []:
            if str(category.get("name", "")).casefold() == category_name.casefold():
                return int(category["id"])

    response.raise_for_status()
    raise RuntimeError(f"Could not create WooCommerce category: {category_name}")


async def test_connection() -> dict:
    """Verify credentials by requesting at most one WooCommerce product."""
    settings = config()
    if not settings:
        raise RuntimeError("WooCommerce is not configured. Add the store URL and API keys to .env.")

    async with httpx.AsyncClient(
        timeout=20,
        verify=settings["verify_ssl"],
        follow_redirects=True,
    ) as client:
        response = await client.get(
            _products_url(settings),
            params={"per_page": 1},
            auth=(settings["consumer_key"], settings["consumer_secret"]),
        )
        response.raise_for_status()
        data = response.json()

    return {
        "mode": "live",
        "message": "WooCommerce connection successful.",
        "products_found_in_sample": len(data) if isinstance(data, list) else 0,
        "ssl_verification": "enabled" if settings["verify_ssl"] else "disabled (local development only)",
    }


async def push_product(product) -> dict:
    """Create a product in WooCommerce or update its linked WooCommerce record."""
    settings = config()
    if not settings:
        return {
            "mode": "demo",
            "id": None,
            "message": "Demo mode: saved locally. Configure WooCommerce credentials in .env to enable live sync.",
        }

    auth = (settings["consumer_key"], settings["consumer_secret"])
    async with httpx.AsyncClient(
        timeout=30,
        verify=settings["verify_ssl"],
        follow_redirects=True,
    ) as client:
        category_id = await _ensure_category(client, settings, product.category)
        product_url = _products_url(settings)
        item = payload(product, category_id)

        if product.woo_product_id:
            response = await client.put(
                f"{product_url}/{product.woo_product_id}", auth=auth, json=item
            )
            # If a previously linked WooCommerce product was deleted manually,
            # recreate it and return the new ID instead of leaving it unsynced.
            if response.status_code == 404:
                response = await client.post(product_url, auth=auth, json=item)
        else:
            response = await client.post(product_url, auth=auth, json=item)

        response.raise_for_status()
        data = response.json()

    return {
        "mode": "live",
        "id": data.get("id"),
        "message": "Product synchronized with WooCommerce.",
    }
