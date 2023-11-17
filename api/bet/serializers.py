from rest_framework import serializers
from users.serializers import UserSerializer

from .models import Bet, BetItem


class BetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetItem
        fields = [
            "id",
            "market",
            "stake",
            "picks",
            "odd",
            "game",
            "win",
            "bet",
            "created_at",
        ]
        read_only_fields = ["win", "bet"]


class BetSerializer(serializers.ModelSerializer):
    bet_items = BetItemSerializer(many=True, required=True)
    owner = UserSerializer(
        default=serializers.CreateOnlyDefault(serializers.CurrentUserDefault()),
        read_only=True,
    )

    class Meta:
        model = Bet
        fields = "__all__"

    def create(self, validated_data):
        user = self.context["request"].user
        bet = Bet.objects.create(shop=validated_data["shop"], owner=user)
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
                    {"non_field_errors": ["Too late to cancel, events started."]}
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
                            "Partial redemption of a betslip is not allowed. Please wait for all events to result before attempting to redeem bets."
                        ]
                    }
                )
        instance.status = "REDEEMED"
        instance.save()
        # update balance
        return instance
