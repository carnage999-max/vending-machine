import pytest

from users.models import User
from tests.factories import BuyerFactory


@pytest.mark.django_db
def test_user_manager_validations():
    manager = User.objects
    with pytest.raises(ValueError):
        manager.create_user(username="", password="pass1234")

    with pytest.raises(ValueError):
        manager.create_user(username="demo", password="pass1234", role="admin")

    superuser = manager.create_superuser(username="boss", password="pass1234")
    assert superuser.is_staff is True
    assert superuser.is_superuser is True
    assert str(superuser) == "boss-(seller)"


@pytest.mark.django_db
def test_deposit_coin_validation():
    user = BuyerFactory()
    with pytest.raises(ValueError):
        user.deposit_coin(3)

    user.deposit_coin(5)
    user.refresh_from_db()
    assert user.deposit == 5
