from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from tenant.models import Tenant
from users.models import Role

from .models import Permission


class AuthTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # tenant name atatched with token
        tenant = Tenant.objects.filter().first()
        token["tenant"] = tenant.name

        return token


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=100)
    password = serializers.CharField(max_length=20)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")
        if email and password:
            user = get_user_model().objects.filter(email=email).first()
            if user is not None:
                if not check_password(password, user.password):
                    raise serializers.ValidationError(
                        {"non_field_errors": ["invalid credentials"]},
                        code="authorization",
                    )
            else:
                raise serializers.ValidationError(
                    {"non_field_errors": ["user doesn't exist"]}, code="authorization"
                )
        else:
            raise serializers.ValidationError(
                {"non_field_errors": ['Must include "username" and "password".']},
                code="authorization",
            )

        data["user"] = user
        return data


class PermissionSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(queryset=Role.objects.all(), slug_field="name")

    class Meta:
        model = Permission
        fields = "__all__"
        read_only_fields = ["is_immutable"]

    def update(self, instance, validated_data):
        if instance.is_immutable:
            raise serializers.ValidationError(
                {"non_field_errors": ["System permissions can't be updated."]}
            )
        return super().update(instance, validated_data)
