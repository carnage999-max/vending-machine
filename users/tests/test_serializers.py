import pytest
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIRequestFactory

from users.serializers import UserSerializer, LogoutSerializer, LogoutAllSerializer
from tests.factories import BuyerFactory


factory = APIRequestFactory()


@pytest.mark.django_db
def test_user_serializer_requires_password():
    serializer = UserSerializer(data={"username": "api_user", "role": "buyer"})
    assert serializer.is_valid()
    with pytest.raises(serializers.ValidationError):
        serializer.save()


@pytest.mark.django_db
def test_user_serializer_update_sets_password():
    user = BuyerFactory()
    serializer = UserSerializer(
        instance=user, data={"password": "newpass123"}, partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    user.refresh_from_db()
    assert user.check_password("newpass123")


def test_logout_serializer_bad_token():
    serializer = LogoutSerializer(data={"refresh": "not-a-valid-token"})
    serializer.is_valid(raise_exception=True)
    with pytest.raises(serializers.ValidationError):
        serializer.save()


@pytest.mark.django_db
def test_logout_all_requires_credentials_when_anonymous():
    request = factory.post("/logout/all/", {})
    serializer = LogoutAllSerializer(data={}, context={"request": request})
    with pytest.raises(serializers.ValidationError):
        serializer.is_valid(raise_exception=True)


@pytest.mark.django_db
def test_logout_all_invalid_credentials():
    user = BuyerFactory()
    request = factory.post("/logout/all/", {})
    serializer = LogoutAllSerializer(
        data={"username": user.username, "password": "wrong"},
        context={"request": request},
    )
    with pytest.raises(AuthenticationFailed):
        serializer.is_valid(raise_exception=True)


@pytest.mark.django_db
def test_logout_all_rejects_inactive_users(monkeypatch):
    user = BuyerFactory()
    user.is_active = False
    user.save()
    request = factory.post("/logout/all/", {})
    monkeypatch.setattr(
        "users.serializers.authenticate", lambda **kwargs: user
    )
    serializer = LogoutAllSerializer(
        data={"username": user.username, "password": "pass1234"},
        context={"request": request},
    )
    with pytest.raises(AuthenticationFailed):
        serializer.is_valid(raise_exception=True)
