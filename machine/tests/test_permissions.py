import pytest
from rest_framework.test import APIRequestFactory

from machine.permissions import IsSellerOwnerOrReadOnly, IsBuyerForDeposit
from tests.factories import SellerFactory, BuyerFactory, ProductFactory


factory = APIRequestFactory()


@pytest.mark.django_db
def test_is_seller_owner_permission():
    perm = IsSellerOwnerOrReadOnly()

    request = factory.get("/products/")
    request.user = None
    assert perm.has_permission(request, None) is True

    request = factory.post("/products/")
    request.user = BuyerFactory()
    assert perm.has_permission(request, None) is False

    seller = SellerFactory()
    request.user = seller
    assert perm.has_permission(request, None) is True

    product = ProductFactory(seller=seller)
    request = factory.patch("/products/")
    request.user = SellerFactory()
    assert perm.has_object_permission(request, None, product) is False

    request.user = seller
    assert perm.has_object_permission(request, None, product) is True

    safe_request = factory.get("/products/")
    assert perm.has_object_permission(safe_request, None, product) is True


@pytest.mark.django_db
def test_is_buyer_for_deposit_permission():
    perm = IsBuyerForDeposit()
    request = factory.post("/deposit/")
    request.user = None
    assert perm.has_permission(request, None) is False

    request.user = SellerFactory()
    assert perm.has_permission(request, None) is False

    request.user = BuyerFactory()
    assert perm.has_permission(request, None) is True
