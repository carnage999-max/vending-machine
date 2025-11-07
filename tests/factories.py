import factory
from django.contrib.auth import get_user_model
from machine.models import Product, Transaction

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    """Base user factory."""

    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    password = "pass1234"
    role = "buyer"
    deposit = 0
    is_active = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", "pass1234")
        return model_class.objects.create_user(password=password, *args, **kwargs)


class SellerFactory(UserFactory):
    role = "seller"


class BuyerFactory(UserFactory):
    role = "buyer"


class ProductFactory(factory.django.DjangoModelFactory):
    """Product factory with automatic seller association."""

    class Meta:
        model = Product

    product_name = factory.Sequence(lambda n: f"Product{n}")
    cost = 50
    amount_available = 10
    seller = factory.SubFactory(SellerFactory)


class TransactionFactory(factory.django.DjangoModelFactory):
    """Transaction factory to simulate purchases."""

    class Meta:
        model = Transaction

    buyer = factory.SubFactory(BuyerFactory)
    product = factory.SubFactory(ProductFactory)
    quantity = 1
    total_spent = factory.LazyAttribute(lambda o: o.product.cost * o.quantity)
    change = [20, 20, 10]
