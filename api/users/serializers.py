import re
import string
from secrets import choice

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from rest_framework import serializers
from shop.models import Shop

from .models import Role


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.SlugRelatedField(queryset=Role.objects.all(), slug_field="name")
    shop = serializers.SlugRelatedField(
        queryset=Shop.objects.all(), slug_field="name", required=False
    )

    def validate_username(self, value):
        if not re.match(
            "^(?=.{1,20}$)(?![_.])(?!.*[_.]{2})[a-zA-Z0-9._]+(?<![_.])$", value
        ):
            raise serializers.ValidationError(
                {
                    "username": [
                        "Invalid username type! Usernames must only contain alphanumeric characters, underscore and dot."
                    ]
                },
            )
        return value

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "first_name",
            "last_name",
            "username",
            "email",
            "password",
            "role",
            "shop",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "is_active", "created_at", "email"]

    def create(self, validated_data):
        request = self.context.get("request")
        tenant = request.tenant
        username = validated_data["username"]
        email = f"{username}@{tenant.schema_name}.com"
        if tenant.schema_name == "public":
            email = f"{username}@{settings.HOSTNAME}.com"
        obj = get_user_model().objects.create_user(**validated_data, email=email)
        return obj

    def update(self, instance, validated_data):
        if "username" in validated_data:
            request = self.context.get("request")
            tenant = request.tenant
            username = validated_data["username"]
            email = f"{username}@{tenant.schema_name}.com"
            validated_data["email"] = email

        return super().update(instance, validated_data)


class UserActivationSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ["password"]

    def validate(self, data):
        request = self.context.get("request")
        user = get_user_model().objects.filter(username=request.user.username).first()
        password = data["password"]
        if user is not None:
            if user.role not in ["admin"]:
                raise serializers.ValidationError("Access denied")
            elif not check_password(password, user.password):
                raise serializers.ValidationError(
                    "Invalid Credentials", code="Authorization"
                )
        else:
            raise serializers.ValidationError(
                "User doesn't exist", code="Authorization"
            )
        data["user"] = user
        return data

    def save(self, instance):
        instance.is_active = True
        temp_password = "".join(
            [choice(string.ascii_uppercase + string.digits) for _ in range(10)]
        )
        instance.set_password(temp_password)
        instance.save()
        return instance


class PasswordSetSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ["password"]


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = "__all__"
        read_only_fields = ["is_immutable"]

    def update(self, instance, validated_data):
        if instance.is_immutable:
            raise serializers.ValidationError(
                {"non_field_errors": ["System roles can't be updated."]}
            )
        return super().update(instance, validated_data)
