from rest_framework import serializers

from .models import Bet, BetItem


class BetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetItem
        fields = ["id", "market", "stake", "picks", "odd", "game"]


class BetSerializer(serializers.ModelSerializer):
    bet_items = BetItemSerializer(many=True, required=True)

    class Meta:
        model = Bet
        fields = "__all__"

    def create(self, validated_data):
        bet = Bet.objects.create(shop=validated_data["shop"])
        for bet_item in validated_data["bet_items"]:
            bet_item["bet"] = bet
            BetItem.objects.create(**bet_item)
        return bet
