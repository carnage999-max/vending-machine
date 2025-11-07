import pytest
from rest_framework import status
from machine.models import Product, Transaction
from tests.factories import BuyerFactory, SellerFactory, ProductFactory


@pytest.mark.django_db
def test_buyer_can_deposit_valid_coin(client, buyer_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.post("/api/machine/deposit/", {"coin": 20})
    assert res.status_code == 200
    assert "deposit" in res.data


@pytest.mark.django_db
def test_buyer_cannot_deposit_invalid_coin(client, buyer_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    res = client.post("/api/machine/deposit/", {"coin": 7})
    assert res.status_code == 400


@pytest.mark.django_db
def test_insufficient_funds_prevents_purchase(client, buyer_token, product):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    client.post("/api/machine/deposit/", {"coin": 20})
    res = client.post("/api/machine/buy/", {"product_id": product.id, "quantity": 1})
    assert res.status_code == 400
    assert "Insufficient" in res.data["non_field_errors"][0]


@pytest.mark.django_db
def test_successful_purchase_returns_correct_change(client, buyer_token, product):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    client.post("/api/machine/deposit/", {"coin": 20})
    client.post("/api/machine/deposit/", {"coin": 50})

    res = client.post("/api/machine/buy/", {"product_id": product.id, "quantity": 1})
    assert res.status_code == 200
    assert res.data["total_spent"] == product.cost
    assert all(c in [5, 10, 20, 50, 100] for c in res.data["change"])


@pytest.mark.django_db
def test_reset_deposit_sets_balance_to_zero(client, buyer_token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token}")
    client.post("/api/machine/deposit/", {"coin": 50})

    res = client.post("/api/machine/reset/")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["message"] == "Deposit reset to 0."

    balance = client.get("/api/users/")
    assert balance.status_code == status.HTTP_200_OK
    assert balance.data[0]["deposit"] == 0


@pytest.mark.django_db
def test_purchase_rolls_back_on_failure(monkeypatch):
    buyer = BuyerFactory()
    seller = SellerFactory()
    product = ProductFactory(seller=seller, amount_available=5, cost=50)
    buyer.deposit = 100
    buyer.save()

    def boom(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(Transaction.objects, "create", boom)

    with pytest.raises(RuntimeError):
        Transaction.execute_purchase(buyer, product, 1)

    buyer.refresh_from_db()
    product.refresh_from_db()

    assert buyer.deposit == 100
    assert product.amount_available == 5
    assert Transaction.objects.count() == 0
