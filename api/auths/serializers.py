from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from users.models import Role

from .models import Permission


class AuthTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user, tenant):
        token = super().get_token(user)
        token["tenant"] = tenant.schema_name
        return token


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    password = serializers.CharField(max_length=20)

    def validate(self, data):
        username = data.get("username")
        password = data.get("password")
        if username and password:
            user = get_user_model().objects.filter(username=username).first()
            if user is not None:
                if not check_password(password, user.password):
                    raise serializers.ValidationError(
                        {"non_field_errors": ["Invalid credentials."]},
                        code="authorization",
                    )
            else:
                raise serializers.ValidationError(
                    {"non_field_errors": ["User doesn't exist."]}, code="authorization"
                )
        else:
            raise serializers.ValidationError(
                {"non_field_errors": ['Must include "username" and "password".']},
                code="authorization",
            )
        if not user.is_active:
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        "This user is deactivated, please contact admin."
                    ]
                },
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


class ModuleSerializer(serializers.Serializer):
    pass
