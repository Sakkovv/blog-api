from typing import Any

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User

INVALID_CREDENTIALS_MESSAGE = "Invalid email or password"

class UserProfileSerializer(serializers.ModelSerializer):
        class Meta:
            model = User
            fields = (
            "id",
            "email",
            "first_name",
            "last_name",
        )
        read_only_fields = (
              "id",
              "email",
        )

class UserUpdateSerializer(serializers.ModelSerializer):
     class Meta:
          model = User
          fields = (
               "first_name",
               "last_name",
          )


class UserRegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    class Meta:
         model = User
         fields = (
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
         )
         read_only_fields = ("id")

    def validate_email(self, value: str) -> str:
        normalized_email = value.strip().lower()
        if User.objects.filter(email=normalized_email).exists():
            raise serializers.ValidationError(
                 "User with this email already exists."
            )
        return normalized_email
    def validate_password(self, value: str) -> str:
         validate_password(value)
         return value
    def create(self, validated_date: dict[str, Any]) -> User:
         return User.objects.create_user(**validated_date)

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        email = attrs["email"].strip().lower()
        password = attrs["password"]

        user = User.objects.filter(email=email).first()
        if (
            user is None
            or not user.is_active
            or not user.check_password(password)
        ):
            raise serializers.ValidationError(INVALID_CREDENTIALS_MESSAGE)
        attrs["user"] = user
        return attrs

