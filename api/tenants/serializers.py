import re

from django.conf import settings
from rest_framework import serializers

from .models import AllTenantUser, Domain, Tenant


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "admin_email", "schema_name"]

    def validate_name(self, value):
        if not re.match("^[a-z0-9]*$", value):
            raise serializers.ValidationError(
                {
                    "name": [
                        "Operator name should only contain alphanumeric lower-case characters."
                    ]
                },
            )

        if value in ["api", "retail", "game", "operator", "public", "admin"]:
            raise serializers.ValidationError(
                {
                    "name": [
                        "Please choose another operator name since this one is already taken."
                    ]
                },
            )

        return value

    def validate_admin_password(self, value):
        if not re.match(
            """^(?=.*[A-Z|a-z])(?=.*[-._!"`'#%&,:;<>=@{}~\$\(\)\*\+\/\\\?\[\]\^\|])(?=.*[0-9]).{10,}$""",
            value,
        ):
            raise serializers.ValidationError(
                {
                    "admin_password": [
                        "Must be greater or equal to 10 characters.",
                        "Must contain at least one letter, one number and one special character.",
                    ]
                },
            )

        return value

    def validate_admin_username(self, value):
        if not re.match(
            "^(?=.{1,20}$)(?![_.])(?!.*[_.]{2})[a-zA-Z0-9._]+(?<![_.])$", value
        ):
            raise serializers.ValidationError(
                {
                    "admin_username": [
                        "Invalid username type! Usernames must only contain alphanumeric characters, underscore and dot."
                    ]
                },
            )
        if len(value) < 1:
            raise serializers.ValidationError(
                {"admin_username": ["username is required."]},
            )

        return value

    def create(self, validated_data):
        # create tenant and domain from tenant name.
        schema_name = validated_data["name"]
        username = validated_data["admin_username"]
        if AllTenantUser.objects.filter(username=username).exists():
            raise serializers.ValidationError(
                {
                    "admin_username": [
                        "Username already exists, please pick another one."
                    ]
                },
            )
        email = f"{username}@{schema_name}.com"
        tenant = Tenant.objects.create(
            **validated_data, admin_email=email, schema_name=schema_name
        )
        Domain.objects.create(
            tenant=tenant,
            domain=f"{tenant.schema_name}.{settings.HOSTNAME}",
            is_primary=True,
        )
        AllTenantUser.objects.create(username=username, tenant=tenant)
        return tenant

    def update(self, instance, validated_data):
        # throw error if public schema is being edited
        if instance.schema_name == "public":
            raise serializers.ValidationError(
                {"non_field_errors": ["Public schema can not be updated."]},
            )
        # check if the user updated is_active and update that field only
        if "is_active" in validated_data:
            instance.is_active = validated_data["is_active"]
            instance.save()
        return instance
