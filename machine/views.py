from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiParameter

from .models import Product, Transaction
from .serializers import (
    ProductSerializer,
    DepositSerializer,
    ResetDepositSerializer,
    BuySerializer,
    TransactionSerializer,
)
from .permissions import IsSellerOwnerOrReadOnly
from users.permissions import IsBuyer


# --- Product Management --- #
@extend_schema(
    summary="Manage vending machine products",
    description=(
        "Sellers can create, update, and delete their own products. "
        "All users (including unauthenticated) can list and view products."
    ),
    responses={200: ProductSerializer},
)
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsSellerOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


# --- Deposit Endpoint --- #
@extend_schema(
    summary="Deposit a coin into your account",
    description=(
        "Buyers can deposit **one coin at a time**. "
        "Accepted coins are: 5, 10, 20, 50, 100 cents."
    ),
    request=DepositSerializer,
    responses={
        200: OpenApiExample(
            "Successful Deposit",
            summary="Valid coin deposited",
            value={"deposit": 70},
        ),
        400: OpenApiExample(
            "Invalid Coin",
            summary="Coin not accepted",
            value={"error": "Invalid coin denomination."},
        ),
    },
    examples=[
        OpenApiExample(
            "Example Deposit",
            value={"coin": 20},
            request_only=True,
        )
    ],
)
class DepositView(APIView):
    permission_classes = [IsBuyer]

    def post(self, request, *args, **kwargs):
        serializer = DepositSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        total = serializer.save()
        return Response({"deposit": total}, status=status.HTTP_200_OK)


# --- Reset Deposit Endpoint --- #
@extend_schema(
    summary="Reset buyer deposit to zero",
    description=(
        "Buyers can reset their deposit back to **0 cents** at any time. "
        "Useful when canceling a purchase or starting over."
    ),
    responses={
        200: OpenApiExample(
            "Deposit Reset",
            summary="Deposit reset successful",
            value={"message": "Deposit reset to 0."},
        )
    },
)
class ResetDepositView(APIView):
    permission_classes = [IsBuyer]

    def post(self, request, *args, **kwargs):
        serializer = ResetDepositSerializer(data={}, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Deposit reset to 0."}, status=status.HTTP_200_OK)


# --- Buy Endpoint --- #
@extend_schema(
    summary="Buy a product",
    description=(
        "Buyers can purchase **one product type** at a time. "
        "Requires sufficient deposit to cover total cost. "
        "Returns total spent, purchased product, and change in coin denominations."
    ),
    request=BuySerializer,
    responses={
        200: TransactionSerializer,
        400: OpenApiExample(
            "Insufficient Funds",
            value={"error": "Insufficient deposit to complete purchase."},
        ),
    },
    examples=[
        OpenApiExample(
            "Purchase Example",
            description="Buyer purchases a Cola costing 25¢, with 70¢ deposit.",
            value={"product_id": 1, "quantity": 1},
            request_only=True,
        ),
        OpenApiExample(
            "Successful Purchase",
            description="Response after successful purchase.",
            value={
                "buyer": "john_doe",
                "product": "Cola",
                "quantity": 1,
                "total_spent": 25,
                "change": [20, 20, 5],
                "created_at": "2025-11-06T12:00:00Z",
            },
            response_only=True,
        ),
    ],
)
class BuyView(generics.GenericAPIView):
    serializer_class = BuySerializer
    permission_classes = [IsBuyer]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        transaction = serializer.save()
        txn_data = TransactionSerializer(transaction).data
        return Response(txn_data, status=status.HTTP_200_OK)
