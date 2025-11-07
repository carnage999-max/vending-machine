from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    def create_user(self, username, password=None, role="buyer", **extra_fields):
        if not username:
            raise ValueError(_("Username is required"))
        if role not in ["buyer", "seller"]:
            raise ValueError(_("Role must be either 'buyer' or 'seller'"))

        user = self.model(username=username, role=role, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(username, password, role="seller", **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ("buyer", "Buyer"),
        ("seller", "Seller"),
    ]

    username = models.CharField(max_length=100, unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    deposit = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return f"{self.username}-({self.role})"

    def deposit_coin(self, coin_value: int):
        """Deposit only valid coin denominations (edge-case safe)."""
        valid_coins = [5, 10, 20, 50, 100]
        if coin_value not in valid_coins:
            raise ValueError(
                f"Invalid coin: {coin_value}. Allowed coins: {valid_coins}"
            )
        self.deposit += coin_value
        self.save()

    def reset_deposit(self):
        """Reset deposit to 0."""
        self.deposit = 0
        self.save()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
