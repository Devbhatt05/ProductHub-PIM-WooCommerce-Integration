"""SQLAlchemy product model."""
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String, Text
from .database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    sku = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=False, default="")
    category = Column(String(100), nullable=False, default="Uncategorized", index=True)
    price = Column(Numeric(12, 2), nullable=False, default=0)
    stock = Column(Integer, nullable=False, default=0)
    attributes = Column(Text, nullable=False, default="{}")
    image_url = Column(String(1000), nullable=False, default="")
    active = Column(Boolean, nullable=False, default=True)
    woo_product_id = Column(Integer, nullable=True, index=True)
    sync_status = Column(String(40), nullable=False, default="Not synced")
    last_synced_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)
