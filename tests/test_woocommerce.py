from decimal import Decimal
from types import SimpleNamespace

from app.woocommerce import payload


def test_woocommerce_payload_maps_product_fields_and_attributes():
    product = SimpleNamespace(
        name="Classic Tee",
        sku="TEE-001",
        description="Cotton T-shirt",
        price=Decimal("499.00"),
        stock=12,
        active=True,
        category="Clothing",
        attributes={"color": "Black", "size": "Medium"},
        image_url="https://example.com/tee.jpg",
    )

    result = payload(product, category_id=7)

    assert result["name"] == "Classic Tee"
    assert result["sku"] == "TEE-001"
    assert result["regular_price"] == "499.00"
    assert result["manage_stock"] is True
    assert result["stock_quantity"] == 12
    assert result["status"] == "publish"
    assert result["categories"] == [{"id": 7}]
    assert {item["name"]: item["options"] for item in result["attributes"]} == {
        "color": ["Black"],
        "size": ["Medium"],
    }
    assert result["images"] == [{"src": "https://example.com/tee.jpg"}]


def test_inactive_product_is_sent_as_draft():
    product = SimpleNamespace(
        name="Draft item",
        sku="DRAFT-1",
        description="",
        price=Decimal("10.00"),
        stock=0,
        active=False,
        category="Uncategorized",
        attributes={},
        image_url="",
    )
    assert payload(product)["status"] == "draft"
