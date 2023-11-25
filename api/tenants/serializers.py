import re

from django.conf import settings
from rest_framework import serializers

from .models import Domain, Tenant


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "admin_email", "schema_name"]

    def validate_admin_password(self, value):
        if len(value) < 6:
            raise serializers.ValidationError(
                {"password": ["Password must be atleast 6 characters."]},
            )
        return value

    def validate_admin_username(self, value):
        if not re.match("^[A-Za-z]*$", value):
            raise serializers.ValidationError(
                {"username": ["Username must be all letters."]},
            )
        if len(value) < 1:
            raise serializers.ValidationError(
                {"Username": ["username is required."]},
            )
        return value

    def create(self, validated_data):
        # create tenant and domain from tenant name.
        schema_name = validated_data["name"]
        email = f"{validated_data['admin_username']}@{schema_name}.com"
        tenant = Tenant.objects.create(
            **validated_data, admin_email=email, schema_name=schema_name
        )
        Domain.objects.create(
            tenant=tenant,
            domain=f"{tenant.schema_name}.{settings.HOSTNAME}",
            is_primary=True,
        )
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
