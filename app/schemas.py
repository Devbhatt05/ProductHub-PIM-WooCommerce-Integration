"""Pydantic request and response schemas."""
from datetime import datetime
from decimal import Decimal
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    sku: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=10000)
    category: str = Field(default="Uncategorized", min_length=1, max_length=100)
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)
    image_url: str = Field(default="", max_length=1000)
    active: bool = True

    @field_validator("sku")
    @classmethod
    def normalize_sku(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("name", "category")
    @classmethod
    def trim_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sku: str
    description: str
    category: str
    price: Decimal
    stock: int
    attributes: dict[str, Any]
    image_url: str
    active: bool
    woo_product_id: int | None
    sync_status: str
    last_synced_at: datetime | None = None


class SyncResult(BaseModel):
    mode: str
    message: str
    woo_product_id: int | None = None
