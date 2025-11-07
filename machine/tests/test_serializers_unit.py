import pytest
from rest_framework.test import APIRequestFactory

from machine.serializers import BuySerializer
from tests.factories import BuyerFactory, ProductFactory


factory = APIRequestFactory()


@pytest.mark.django_db
def test_buy_serializer_quantity_positive():
    buyer = BuyerFactory()
    request = factory.post("/buy/", {})
    request.user = buyer

    serializer = BuySerializer(
        data={"product_id": 999, "quantity": 0}, context={"request": request}
    )
    assert serializer.is_valid() is False
    assert "Quantity must be positive." in serializer.errors["non_field_errors"][0]


@pytest.mark.django_db
def test_buy_serializer_product_not_found():
    buyer = BuyerFactory()
    buyer.deposit = 100
    buyer.save()

    request = factory.post("/buy/", {})
    request.user = buyer

    serializer = BuySerializer(
        data={"product_id": 999, "quantity": 1}, context={"request": request}
    )
    assert serializer.is_valid() is False
    assert "Product not found." in serializer.errors["non_field_errors"][0]


@pytest.mark.django_db
def test_buy_serializer_inventory_and_deposit_checks():
    product = ProductFactory(amount_available=1, cost=50)
    buyer = BuyerFactory()
    buyer.deposit = 50
    buyer.save()

    request = factory.post("/buy/", {})
    request.user = buyer

    serializer = BuySerializer(
        data={"product_id": product.id, "quantity": 2}, context={"request": request}
    )
    assert serializer.is_valid() is False
    assert "Not enough items available." in serializer.errors["non_field_errors"][0]

    buyer.deposit = 10
    buyer.save()
    request.user = buyer
    serializer = BuySerializer(
        data={"product_id": product.id, "quantity": 1}, context={"request": request}
    )
    assert serializer.is_valid() is False
    assert "Insufficient deposit" in serializer.errors["non_field_errors"][0]
