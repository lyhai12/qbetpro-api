from datetime import datetime, timezone

from game.serializers import GameInstanceSerializer
from game.utils import get_market_odd
from rest_framework import serializers
from users.serializers import UserSerializer

from .models import Bet, BetItem


class BetItemReadSerializer(serializers.ModelSerializer):
    game = GameInstanceSerializer(read_only=True)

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
        read_only_fields = ["win", "bet", "odd"]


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
        read_only_fields = ["win", "bet", "odd"]

    def validate(self, attrs):
        hts = ["HEADS", "TAILS", "EVENS"]
        if attrs["market"] == "Win":
            nums = map(int, attrs["picks"].split(","))
            for num in nums:
                if num > 80 or num < 1:
                    raise serializers.ValidationError(
                        {"non_field_errors": ["Invalid bet selections."]}, code=400
                    )
        else:
            pick = attrs["picks"]
            if pick not in hts:
                raise serializers.ValidationError(
                    {"non_field_errors": ["Invalid bet selections."]}, code=400
                )

        return super().validate(attrs)

    def validate_game(self, game):
        if game.status != "OPEN":
            raise serializers.ValidationError(
                {"non_field_errors": ["Too late to place bet, events closed."]}
            )
        return game


class BetReadSerializer(serializers.ModelSerializer):
    bet_items = BetItemReadSerializer(many=True, required=True)
    owner = UserSerializer(
        default=serializers.CreateOnlyDefault(serializers.CurrentUserDefault()),
        read_only=True,
    )
    now = serializers.SerializerMethodField("get_now", read_only=True)

    def get_now(self, data):
        now = datetime.now(tz=timezone.utc).isoformat()
        return now

    class Meta:
        model = Bet
        fields = "__all__"
        read_only_fields = ["status", "owner", "shop", "owner"]


class BetSerializer(serializers.ModelSerializer):
    bet_items = BetItemSerializer(many=True, required=True)
    owner = UserSerializer(
        default=serializers.CreateOnlyDefault(serializers.CurrentUserDefault()),
        read_only=True,
    )

    class Meta:
        model = Bet
        fields = "__all__"
        read_only_fields = ["status", "owner", "shop", "owner"]

    def create(self, validated_data):
        user = self.context["request"].user
        shop = user.shop
        bet = Bet.objects.create(shop=shop, owner=user)
        for bet_item in validated_data["bet_items"]:
            bet_item["bet"] = bet
            # validate min and max stake with shop
            if (
                float(bet_item["stake"]) < shop.min_stake
                or float(bet_item["stake"]) > shop.max_stake
            ):
                raise serializers.ValidationError(
                    {"non_field_errors": ["You have provided invalid stake amount."]}
                )
            # get odd based on game
            bet_item["odd"] = get_market_odd(bet_item["market"], bet_item["picks"])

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
