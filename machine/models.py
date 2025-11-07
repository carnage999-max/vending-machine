from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from users.models import User


class Product(models.Model):
    product_name = models.CharField(max_length=100)
    cost = models.PositiveIntegerField()
    amount_available = models.PositiveIntegerField(default=0)
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name="products")

    def clean(self):
        """Ensure cost is positive and a multiple of 5."""
        if self.cost <= 0:
            raise ValidationError("Cost must be greater than 0.")
        if self.cost % 5 != 0:
            raise ValidationError("Cost must be in multiples of 5.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_name} - {self.cost}cents"


class Transaction(models.Model):
    buyer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="transactions"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="transactions"
    )
    quantity = models.PositiveIntegerField()
    total_spent = models.PositiveIntegerField()
    change = models.JSONField(default=list)
    created_at = models.DateTimeField(default=timezone.now)

    @staticmethod
    def calculate_change(change_amount):
        """Return change in valid denominations."""
        coins = [100, 50, 20, 10, 5]
        result = []
        for coin in coins:
            while change_amount >= coin:
                result.append(coin)
                change_amount -= coin
        return result

    @classmethod
    def execute_purchase(cls, buyer: User, product: Product, quantity: int):
        """Perform a purchase atomically, handling all edge cases safely."""
        if buyer.role != "buyer":
            raise ValidationError("Only buyers can make purchases.")

        if quantity <= 0:
            raise ValidationError("Quantity must be greater than zero.")

        if product.amount_available < quantity:
            raise ValidationError("Not enough items available.")

        total_cost = product.cost * quantity
        if buyer.deposit < total_cost:
            raise ValidationError("Insufficient funds to complete purchase.")

        change_amount = buyer.deposit - total_cost
        change_coins = cls.calculate_change(change_amount)

        # Use atomic transaction to prevent race conditions
        with transaction.atomic():
            # Decrement stock
            product.amount_available -= quantity
            product.save()

            # Reset buyer deposit
            buyer.deposit = 0
            buyer.save()

            # Record transaction
            txn = cls.objects.create(
                buyer=buyer,
                product=product,
                quantity=quantity,
                total_spent=total_cost,
                change=change_coins,
            )

        return txn

    def __str__(self):
        return f"Transaction({self.buyer.username} bought {self.product.product_name})"
