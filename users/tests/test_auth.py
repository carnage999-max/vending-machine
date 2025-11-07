import pytest
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

User = get_user_model()


@pytest.mark.django_db
def test_user_registration(client):
    data = {"username": "new_buyer", "password": "pass1234", "role": "buyer"}
    res = client.post("/api/users/register/", data)
    assert res.status_code == 201
    assert User.objects.filter(username="new_buyer").exists()


@pytest.mark.django_db
def test_jwt_login_and_duplicate_session(client, seller):
    # First login succeeds
    res1 = client.post(
        "/api/users/token/", {"username": seller.username, "password": "pass1234"}
    )
    assert res1.status_code == 200

    # Second login triggers session conflict
    res2 = client.post(
        "/api/users/token/", {"username": seller.username, "password": "pass1234"}
    )
    assert res2.status_code == 401
    assert "active session" in res2.data["detail"]


@pytest.mark.django_db
def test_logout_all_blacklists_tokens(client, buyer, buyer_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.post("/api/users/logout/all/")
    assert res.status_code == 205


@pytest.mark.django_db
def test_logout_revokes_refresh_token(client, buyer_refresh_token, buyer_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.post("/api/users/logout/", {"refresh": buyer_refresh_token})
    assert res.status_code == status.HTTP_205_RESET_CONTENT

    refresh_attempt = client.post(
        "/api/users/token/refresh/", {"refresh": buyer_refresh_token}
    )
    assert refresh_attempt.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_user_create_endpoint_without_auth(client):
    payload = {"username": "api_user", "password": "apipass123", "role": "buyer"}
    res = client.post("/api/users/", payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username="api_user").exists()


@pytest.mark.django_db
def test_user_list_requires_auth(client):
    res = client.get("/api/users/")
    assert res.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_user_list_returns_only_authenticated_user(client, seller_token, seller):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {seller_token}")
    res = client.get("/api/users/")
    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) == 1
    assert res.data[0]["id"] == seller.id


@pytest.mark.django_db
def test_user_can_update_own_account(client, buyer_token, buyer):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.patch(f"/api/users/{buyer.id}/", {"username": "renamed_buyer"})
    assert res.status_code == status.HTTP_200_OK
    assert res.data["username"] == "renamed_buyer"


@pytest.mark.django_db
def test_user_can_delete_self(client, buyer_token, buyer):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.delete(f"/api/users/{buyer.id}/")
    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert not User.objects.filter(id=buyer.id).exists()


@pytest.mark.django_db
def test_logout_all_with_credentials_when_logged_out(client, buyer):
    login = client.post(
        "/api/users/token/", {"username": buyer.username, "password": "pass1234"}
    )
    assert login.status_code == status.HTTP_200_OK

    second = client.post(
        "/api/users/token/", {"username": buyer.username, "password": "pass1234"}
    )
    assert second.status_code == status.HTTP_401_UNAUTHORIZED

    res = client.post(
        "/api/users/logout/all/",
        {"username": buyer.username, "password": "pass1234"},
    )
    assert res.status_code == status.HTTP_205_RESET_CONTENT

    third = client.post(
        "/api/users/token/", {"username": buyer.username, "password": "pass1234"}
    )
    assert third.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_expired_outstanding_tokens_do_not_block_login(client, buyer):
    first = client.post(
        "/api/users/token/", {"username": buyer.username, "password": "pass1234"}
    )
    assert first.status_code == status.HTTP_200_OK

    OutstandingToken.objects.filter(user=buyer).update(
        expires_at=timezone.now() - timedelta(minutes=5)
    )

    second = client.post(
        "/api/users/token/", {"username": buyer.username, "password": "pass1234"}
    )
    assert second.status_code == status.HTTP_200_OK
