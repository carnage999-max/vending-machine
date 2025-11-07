from rest_framework import permissions


class IsAuthenticatedAndActive(permissions.BasePermission):
    """
    Global permission check for authenticated and active users.
    """

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.is_active
        )


class IsBuyer(permissions.BasePermission):
    """
    Allows access only to users with the 'buyer' role.
    """

    message = "Only users with the 'buyer' role can perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "buyer"
        )


class IsSeller(permissions.BasePermission):
    """
    Allows access only to users with the 'seller' role.
    """

    message = "Only users with the 'seller' role can perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "seller"
        )
