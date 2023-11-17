from rest_framework import serializers

from .models import Shop


class ShopSerializer(serializers.ModelSerializer):
    balance = serializers.DecimalField(decimal_places=2, max_digits=10, read_only=True)

    class Meta:
        model = Shop
        fields = "__all__"
