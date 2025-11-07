from rest_framework import permissions


class IsSellerOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow only the seller who created the product
    to update or delete it. Others can only read.
    """

    message = "You must be the owner of this product to modify it."

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "seller"
        )

    def has_object_permission(self, request, view, obj):
        # Safe methods (GET, HEAD, OPTIONS) are allowed for everyone
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions only for the seller who owns the product
        return obj.seller == request.user and request.user.role == "seller"


class IsBuyerForDeposit(permissions.BasePermission):
    """
    Ensures that only a buyer can perform deposit or buy actions.
    """

    message = "Only buyers can deposit money or make purchases."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "buyer"
        )
