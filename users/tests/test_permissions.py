import pytest
from rest_framework.test import APIRequestFactory

from users.permissions import IsAuthenticatedAndActive, IsBuyer, IsSeller
from tests.factories import BuyerFactory, SellerFactory


factory = APIRequestFactory()


import pytest


@pytest.mark.django_db
def test_is_authenticated_and_active():
    perm = IsAuthenticatedAndActive()
    request = factory.get("/users/")
    request.user = None
    assert perm.has_permission(request, None) is False

    user = BuyerFactory()
    request.user = user
    assert perm.has_permission(request, None) is True

    user.is_active = False
    user.save()
    assert perm.has_permission(request, None) is False


@pytest.mark.django_db
def test_role_permissions():
    buyer_perm = IsBuyer()
    seller_perm = IsSeller()
    request = factory.get("/")
    request.user = BuyerFactory()
    assert buyer_perm.has_permission(request, None) is True
    assert seller_perm.has_permission(request, None) is False

    request.user = SellerFactory()
    assert seller_perm.has_permission(request, None) is True
    assert buyer_perm.has_permission(request, None) is False
