import re

from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import serializers
from shop.models import Shop
from tenants.models import AllTenantUser

from .models import Role


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.SlugRelatedField(queryset=Role.objects.all(), slug_field="name")
    shop = serializers.SlugRelatedField(
        queryset=Shop.objects.all(), slug_field="name", required=False
    )

    def validate_shop(self, shop):
        # check if there are 10 users assigned to shop while creating
        count = get_user_model().objects.filter(shop=shop).count()
        if count >= 10:
            raise serializers.ValidationError(
                {
                    "shop": [
                        "The shop you selected already has 10 users. The maximum count of users allowed per shop is 10."
                    ]
                },
            )
        return shop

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

    def validate_password(self, value):
        if not re.match(
            """^(?=.*[A-Z|a-z])(?=.*[-._!"`'#%&,:;<>=@{}~\$\(\)\*\+\/\\\?\[\]\^\|])(?=.*[0-9]).{10,}$""",
            value,
        ):
            raise serializers.ValidationError(
                {
                    "password": [
                        "Must be greater or equal to 10 characters.",
                        "Must contain at least one letter, one number and one special character.",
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
            "password_changed",
            "role",
            "shop",
            "is_active",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "is_active",
            "password_changed",
            "created_at",
            "email",
        ]

    def create(self, validated_data):
        request = self.context.get("request")
        tenant = request.tenant
        username = validated_data["username"]

        # check username already exists in tenant user
        if AllTenantUser.objects.filter(username=username).exists():
            raise serializers.ValidationError(
                {"username": ["Username already exists, please pick another one."]},
            )
        email = f"{username}@{tenant.schema_name}.com"
        if tenant.schema_name == "public":
            email = f"{username}@{settings.HOSTNAME}.com"
        user = get_user_model().objects.create_user(**validated_data, email=email)
        # create the user in tenant
        AllTenantUser.objects.create(username=user.username, tenant=tenant)

        return user

    def update(self, instance, validated_data):
        if "username" in validated_data:
            request = self.context.get("request")
            tenant = request.tenant
            username = validated_data["username"]
            email = f"{username}@{tenant.schema_name}.com"
            validated_data["email"] = email
            # check if username is getting updated and update the tenant username
            if username != instance.username:
                if AllTenantUser.objects.filter(username=username).exists():
                    raise serializers.ValidationError(
                        {
                            "username": [
                                "Username already exists, please pick another one."
                            ]
                        },
                    )
                tenant_user = AllTenantUser.objects.get(username=instance.username)
                tenant_user.username = username
                tenant_user.save()
        if "password" in validated_data:
            instance.set_password(validated_data["password"])
            instance.password_changed = True
            validated_data.pop("password")

        return super().update(instance, validated_data)


class PasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(max_length=50, required=True)
    new_password = serializers.CharField(max_length=50, required=True)

    def validate_new_password(self, value):
        if not re.match(
            """^(?=.*[A-Z|a-z])(?=.*[-._!"`'#%&,:;<>=@{}~\$\(\)\*\+\/\\\?\[\]\^\|])(?=.*[0-9]).{10,}$""",
            value,
        ):
            raise serializers.ValidationError(
                [
                    "Must be greater or equal to 10 characters.",
                    "Must contain at least one letter, one number and one special character.",
                ]
            )

        return value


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
