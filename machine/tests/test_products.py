import pytest
from rest_framework import status


@pytest.mark.django_db
def test_seller_can_create_product(client, seller_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {seller_token}")
    res = client.post(
        "/api/machine/products/",
        {"product_name": "Snack", "cost": 50, "amount_available": 10},
    )
    assert res.status_code == 201
    assert res.data["product_name"] == "Snack"


@pytest.mark.django_db
def test_product_cost_must_be_multiple_of_five(client, seller_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {seller_token}")
    res = client.post(
        "/api/machine/products/",
        {"product_name": "Invalid", "cost": 23, "amount_available": 5},
    )
    assert res.status_code == 400


@pytest.mark.django_db
def test_product_cost_must_be_positive(client, seller_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {seller_token}")
    res = client.post(
        "/api/machine/products/",
        {"product_name": "Freebie", "cost": 0, "amount_available": 1},
    )
    assert res.status_code == 400


@pytest.mark.django_db
def test_anonymous_can_view_but_not_create_product(client, product):
    res_get = client.get("/api/machine/products/")
    assert res_get.status_code == 200

    res_post = client.post(
        "/api/machine/products/", {"product_name": "Snack", "cost": 50}
    )
    assert res_post.status_code == 401
