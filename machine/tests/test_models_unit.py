import pytest
from django.core.exceptions import ValidationError

from machine.models import Product, Transaction
from tests.factories import (
    BuyerFactory,
    SellerFactory,
    ProductFactory,
    TransactionFactory,
)


@pytest.mark.django_db
def test_product_clean_requires_positive_multiple_of_five():
    seller = SellerFactory()
    product = Product(product_name="Invalid", cost=0, amount_available=1, seller=seller)

    with pytest.raises(ValidationError) as exc:
        product.clean()
    assert "Cost must be greater than 0." in str(exc.value)

    product.cost = 7
    with pytest.raises(ValidationError) as exc:
        product.clean()
    assert "multiples of 5" in str(exc.value)


@pytest.mark.django_db
def test_execute_purchase_validation_errors():
    seller = SellerFactory()
    product = ProductFactory(seller=seller, amount_available=1, cost=50)

    with pytest.raises(ValidationError):
        Transaction.execute_purchase(seller, product, 1)

    buyer = BuyerFactory()
    buyer.deposit = 100
    buyer.save()

    with pytest.raises(ValidationError):
        Transaction.execute_purchase(buyer, product, 0)

    with pytest.raises(ValidationError):
        Transaction.execute_purchase(buyer, product, 2)

    product.amount_available = 1
    product.save()
    buyer.deposit = 40
    buyer.save()
    with pytest.raises(ValidationError):
        Transaction.execute_purchase(buyer, product, 1)


@pytest.mark.django_db
def test_transaction_str_representation():
    txn = TransactionFactory()
    assert (
        str(txn)
        == f"Transaction({txn.buyer.username} bought {txn.product.product_name})"
    )
