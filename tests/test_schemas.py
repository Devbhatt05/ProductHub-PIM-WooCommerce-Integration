from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas import ProductIn


def test_product_input_normalizes_sku_and_trims_text():
    product = ProductIn(
        name="  Classic Tee  ",
        sku=" tee-001 ",
        category=" Clothing ",
        price="499.00",
        stock=5,
        attributes={"color": "Black"},
    )
    assert product.name == "Classic Tee"
    assert product.sku == "TEE-001"
    assert product.category == "Clothing"
    assert product.price == Decimal("499.00")


def test_product_input_rejects_negative_stock():
    with pytest.raises(ValidationError):
        ProductIn(name="Item", sku="ITEM-1", price=100, stock=-1)


def test_product_input_rejects_negative_price():
    with pytest.raises(ValidationError):
        ProductIn(name="Item", sku="ITEM-1", price=-1, stock=0)
