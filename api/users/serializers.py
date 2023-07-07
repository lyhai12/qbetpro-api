import string
from secrets import choice

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(read_only=True)

    def validate_email(self, value):
        lower_email = value.lower()
        if get_user_model().objects.filter(email__iexact=lower_email).exists():
            raise serializers.ValidationError("Email Address Already in Use")
        return lower_email

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "phone",
            "role",
            "gender",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["is_active"]

    def create(self, validated_data):
        new_user = get_user_model().objects.create_user(**validated_data)

        if self.context.get("request").user.is_authenticated:
            new_user.save()
            return new_user
        new_user.is_active = False
        new_user.save()
        return new_user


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
