import pytest
from rest_framework import status
from rest_framework.test import APIClient

from tests.factories import BuyerFactory, SellerFactory, ProductFactory


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def buyer(db):
    buyer = BuyerFactory()
    assert buyer.check_password("pass1234")
    return buyer


@pytest.fixture
def seller(db):
    return SellerFactory()


@pytest.fixture
def product(seller):
    return ProductFactory(seller=seller)


@pytest.fixture
def buyer_tokens(client, buyer):
    res = client.post(
        "/api/users/token/",
        {"username": buyer.username, "password": "pass1234"},
        format="json",
    )
    assert res.status_code == status.HTTP_200_OK, res.content
    return res.data


@pytest.fixture
def buyer_token(buyer_tokens):
    return buyer_tokens["access"]


@pytest.fixture
def buyer_refresh_token(buyer_tokens):
    return buyer_tokens["refresh"]


@pytest.fixture
def seller_tokens(client, seller):
    res = client.post(
        "/api/users/token/",
        {"username": seller.username, "password": "pass1234"},
        format="json",
    )
    assert res.status_code == status.HTTP_200_OK
    return res.data


@pytest.fixture
def seller_token(seller_tokens):
    return seller_tokens["access"]
