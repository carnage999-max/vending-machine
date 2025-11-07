from django.contrib.auth import get_user_model
from rest_framework import generics, status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from drf_spectacular.utils import extend_schema, OpenApiExample

from .serializers import (
    RegisterSerializer,
    CustomTokenObtainPairSerializer,
    LogoutSerializer,
    LogoutAllSerializer,
    UserSerializer,
)
from .permissions import IsAuthenticatedAndActive

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for the user resource.

    POST /api/users/ remains open for registration while other actions require
    authentication and only expose the authenticated user's record (unless staff).
    """

    serializer_class = UserSerializer
    queryset = User.objects.all()
    permission_classes = [IsAuthenticatedAndActive]

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.is_staff:
            return User.objects.all()
        if user.is_authenticated:
            return User.objects.filter(pk=user.pk)
        return User.objects.none()


# --- Register Endpoint --- #
@extend_schema(
    summary="Register a new user",
    description=(
        "Registers a new user with a chosen role (`buyer` or `seller`). "
        "`POST /register/` does not require authentication."
    ),
    request=RegisterSerializer,
    responses={
        201: OpenApiExample(
            "User Created",
            value={
                "id": 1,
                "username": "new_user",
                "role": "buyer",
            },
        ),
    },
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


# --- Login (Token Obtain) --- #
@extend_schema(
    summary="Login and obtain JWT tokens",
    description=(
        "Authenticates user credentials and returns JWT `access` and `refresh` tokens. "
        "If another session is already active, the user receives an error message."
    ),
    responses={
        200: OpenApiExample(
            "Login Success",
            value={
                "refresh": "<refresh_token>",
                "access": "<access_token>",
                "username": "john_doe",
                "role": "buyer",
            },
        ),
        401: OpenApiExample(
            "Duplicate Session",
            value={"detail": "There is already an active session using your account."},
        ),
    },
)
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


# --- Logout --- #
@extend_schema(
    summary="Logout current session",
    description=(
        "Blacklists the current refresh token, effectively logging the user out. "
        "Access token will also become invalid once it expires."
    ),
    request=LogoutSerializer,
    responses={
        205: OpenApiExample(
            "Logout Success",
            value={"message": "Logout successful."},
        ),
    },
)
class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticatedAndActive]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Logout successful."}, status=status.HTTP_205_RESET_CONTENT
        )


# --- Logout All --- #
@extend_schema(
    summary="Logout from all sessions",
    description=(
        "Blacklists all outstanding tokens for the user. "
        "Useful for terminating all devices or browsers currently logged in."
    ),
    responses={
        205: OpenApiExample(
            "Logout All Success",
            value={"message": "All sessions have been terminated."},
        ),
    },
)
class LogoutAllView(generics.GenericAPIView):
    serializer_class = LogoutAllSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "All sessions have been terminated."},
            status=status.HTTP_205_RESET_CONTENT,
        )
