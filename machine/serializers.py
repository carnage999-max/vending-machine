from rest_framework import serializers
from .models import Product, Transaction
from users.models import User


class ProductSerializer(serializers.ModelSerializer):
    seller = serializers.ReadOnlyField(source="seller.username")

    class Meta:
        model = Product
        fields = ["id", "product_name", "cost", "amount_available", "seller"]

    def validate_cost(self, value):
        if value <= 0:
            raise serializers.ValidationError("Cost must be greater than 0.")
        if value % 5 != 0:
            raise serializers.ValidationError("Cost must be in multiples of 5.")
        return value


class DepositSerializer(serializers.Serializer):
    """Handles buyer deposit actions."""

    coin = serializers.IntegerField()

    def validate_coin(self, value):
        if value not in [5, 10, 20, 50, 100]:
            raise serializers.ValidationError("Invalid coin denomination.")
        return value

    def save(self, **kwargs):
        user = self.context["request"].user
        coin = self.validated_data["coin"]
        user.deposit_coin(coin)
        return user.deposit


class ResetDepositSerializer(serializers.Serializer):
    """Handles deposit reset."""

    def save(self, **kwargs):
        user = self.context["request"].user
        user.reset_deposit()
        return 0


class BuySerializer(serializers.Serializer):
    """Handles the purchase of a single product."""

    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField()

    def validate(self, data):
        product_id = data["product_id"]
        quantity = data["quantity"]

        if quantity <= 0:
            raise serializers.ValidationError("Quantity must be positive.")

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise serializers.ValidationError("Product not found.")

        if product.amount_available < quantity:
            raise serializers.ValidationError("Not enough items available.")

        user = self.context["request"].user
        if user.deposit < product.cost * quantity:
            raise serializers.ValidationError(
                "Insufficient deposit to complete purchase."
            )

        data["product"] = product
        return data

    def create(self, validated_data):
        user = self.context["request"].user
        product = validated_data["product"]
        quantity = validated_data["quantity"]

        txn = Transaction.execute_purchase(user, product, quantity)
        return txn


class TransactionSerializer(serializers.ModelSerializer):
    product = serializers.StringRelatedField()
    buyer = serializers.StringRelatedField()

    class Meta:
        model = Transaction
        fields = [
            "id",
            "buyer",
            "product",
            "quantity",
            "total_spent",
            "change",
            "created_at",
        ]
