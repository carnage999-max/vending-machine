from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenObtainSerializer,
)
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer used for user CRUD endpoints."""

    password = serializers.CharField(write_only=True, min_length=6, required=False)

    class Meta:
        model = User
        fields = ["id", "username", "password", "role", "deposit", "created_at"]
        read_only_fields = ["id", "deposit", "created_at"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        if not password:
            raise serializers.ValidationError(
                {"password": "This field is required."},
            )
        return User.objects.create_user(password=password, **validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ["id", "username", "password", "role"]

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Override default login to detect existing active sessions.
    """

    def validate(self, attrs):
        data = TokenObtainSerializer.validate(self, attrs)
        user = self.user

        # Check for valid, non-blacklisted tokens
        now = timezone.now()
        active_tokens = OutstandingToken.objects.filter(user=user)
        for token in active_tokens:
            if token.expires_at and token.expires_at <= now:
                token.delete()
                continue
            if not BlacklistedToken.objects.filter(token=token).exists():
                raise AuthenticationFailed(
                    detail="There is already an active session using your account.",
                    code="session_conflict",
                )

        # Issue a new token
        refresh = self.get_token(user)
        data["refresh"] = str(refresh)
        data["access"] = str(refresh.access_token)
        data["username"] = user.username
        data["role"] = user.role
        return data


class LogoutSerializer(serializers.Serializer):
    """Single session logout."""

    refresh = serializers.CharField()
    default_error_messages = {"bad_token": "Token is invalid or expired."}

    def validate(self, attrs):
        self.token = attrs["refresh"]
        return attrs

    def save(self, **kwargs):
        from rest_framework_simplejwt.tokens import RefreshToken

        try:
            token = RefreshToken(self.token)
            token.blacklist()
        except Exception:
            self.fail("bad_token")


class LogoutAllSerializer(serializers.Serializer):
    """Logout from all active sessions (blacklist all tokens)."""

    username = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True, required=False)

    def validate(self, attrs):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            self.user = user
            return attrs

        username = attrs.get("username")
        password = attrs.get("password")
        if not username or not password:
            raise serializers.ValidationError(
                "Provide username and password to terminate sessions."
            )

        user = authenticate(username=username, password=password)
        if not user:
            raise AuthenticationFailed("Invalid credentials.")
        if not user.is_active:
            raise AuthenticationFailed("User account is disabled.")

        self.user = user
        return attrs

    def save(self, **kwargs):
        tokens = OutstandingToken.objects.filter(user=self.user)
        for token in tokens:
            BlacklistedToken.objects.get_or_create(token=token)
