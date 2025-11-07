from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, DepositView, ResetDepositView, BuyView

router = DefaultRouter()
router.register(r"products", ProductViewSet, basename="product")

urlpatterns = [
    path("", include(router.urls)),
    path("deposit/", DepositView.as_view(), name="deposit"),
    path("reset/", ResetDepositView.as_view(), name="reset"),
    path("buy/", BuyView.as_view(), name="buy"),
]
