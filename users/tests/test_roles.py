import pytest
from rest_framework import status

from tests.factories import SellerFactory


@pytest.mark.django_db
def test_buyer_cannot_create_product(client, buyer_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.post(
        "/api/machine/products/",
        {"product_name": "Candy", "cost": 20, "amount_available": 10},
    )
    assert res.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_seller_can_create_product(client, seller_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {seller_token}")
    res = client.post(
        "/api/machine/products/",
        {"product_name": "Cola", "cost": 50, "amount_available": 10},
    )
    assert res.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
def test_seller_cannot_edit_other_seller_product(client, product):
    other_seller = SellerFactory()
    other_token = client.post(
        "/api/users/token/",
        {"username": other_seller.username, "password": "pass1234"},
    ).data["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {other_token}")
    res = client.patch(
        f"/api/machine/products/{product.id}/",
        {"product_name": "Hacked"},
    )
    assert res.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_seller_cannot_buy_or_deposit(client, seller_token, product):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {seller_token}")

    res = client.post("/api/machine/deposit/", {"coin": 50})
    assert res.status_code == status.HTTP_403_FORBIDDEN

    res = client.post("/api/machine/buy/", {"product_id": product.id, "quantity": 1})
    assert res.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_buyer_can_use_buyer_endpoints(client, buyer_token, product):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")

    for coin in [20, 50]:
        res = client.post("/api/machine/deposit/", {"coin": coin})
        assert res.status_code == status.HTTP_200_OK

    res = client.post("/api/machine/buy/", {"product_id": product.id, "quantity": 1})
    assert res.status_code == status.HTTP_200_OK
    assert "change" in res.data
