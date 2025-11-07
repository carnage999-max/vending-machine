import pytest
from django.contrib.auth.models import AnonymousUser
from rest_framework.permissions import AllowAny
from rest_framework.test import APIRequestFactory

from users.views import UserViewSet
from tests.factories import BuyerFactory, SellerFactory


factory = APIRequestFactory()


@pytest.mark.django_db
def test_user_viewset_queryset_behaviour():
    staff = SellerFactory()
    staff.is_staff = True
    staff.save()
    other_user = BuyerFactory()

    view = UserViewSet()

    request = factory.get("/api/users/")
    request.user = staff
    view.request = request
    qs = view.get_queryset()
    assert other_user in qs

    request = factory.get("/api/users/")
    request.user = other_user
    view.request = request
    qs = view.get_queryset()
    assert list(qs) == [other_user]

    request = factory.get("/api/users/")
    request.user = AnonymousUser()
    view.request = request
    qs = view.get_queryset()
    assert list(qs) == []


def test_user_viewset_permissions():
    view = UserViewSet()
    view.action = "create"
    perms = view.get_permissions()
    assert any(isinstance(perm, AllowAny) for perm in perms)

    view.action = "list"
    perms = view.get_permissions()
    assert not any(isinstance(perm, AllowAny) for perm in perms)
