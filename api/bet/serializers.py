from rest_framework import serializers

from .models import Bet, BetItem


class BetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bet
        fields = "__all__"


class BetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetItem
        fields = "__all__"
