from rest_framework import serializers

from .models import Bet, BetItem


class BetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetItem
        fields = ["id", "market", "stake", "picks", "odd", "game", "win", "bet"]
        read_only_fields = ["win", "bet"]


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


class CancelBetSerializer(serializers.ModelSerializer):
    bet_items = BetItemSerializer(many=True, required=False, read_only=True)

    class Meta:
        model = Bet
        fields = ["id", "shop", "status", "bet_items"]
        read_only_fields = ["shop", "status", "bet_items"]

    def update(self, instance, validated_data):
        # validate
        if instance.status != "PENDING":
            raise serializers.ValidationError(
                {"non_field_errors": ["Bet status already updated."]}
            )
        bet_items = BetItem.objects.filter(bet=instance)
        for bet_item in bet_items:
            game = bet_item.game
            if game.status != "OPEN":
                raise serializers.ValidationError(
                    {
                        "non_field_errors": [
                            "There are already completed games in your bet slip."
                        ]
                    }
                )
        instance.status = "CANCELLED"
        instance.save()
        return instance


class RedeemBetSerializer(serializers.ModelSerializer):
    bet_items = BetItemSerializer(many=True, required=False, read_only=True)

    class Meta:
        model = Bet
        fields = ["id", "shop", "status", "bet_items"]
        read_only_fields = ["shop", "status", "bet_items"]

    def update(self, instance, validated_data):
        if instance.status != "PENDING":
            raise serializers.ValidationError(
                {"non_field_errors": ["Bet status already updated."]}
            )
        bet_items = BetItem.objects.filter(bet=instance)
        for bet_item in bet_items:
            game = bet_item.game
            if game.status != "CLOSED":
                raise serializers.ValidationError(
                    {
                        "non_field_errors": [
                            "There are uncomplete games that are running."
                        ]
                    }
                )
        instance.status = "REDEEMED"
        instance.save()
        # update balance
        return instance
