from datetime import datetime

from django.utils import timezone
from game.models import GameState
from game.serializers import GameInstanceSerializer
from game.utils import get_market_odd
from rest_framework import serializers
from users.serializers import UserSerializer

from .models import Bet, BetItem
from .utils import keno_validator, spin_validator


class BetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetItem
        fields = "__all__"
        read_only_fields = ["id", "win", "bet", "odd", "created_at", "updated_at"]

    def validate(self, attrs):
        if attrs["game"].game.name == "keno" or attrs["game"].game.name == "redkeno":
            keno_validator(attrs)
        if attrs["game"].game.name == "spin":
            spin_validator(attrs)

        return super().validate(attrs)

    def validate_game(self, game):
        if game.status != "OPEN":
            raise serializers.ValidationError(
                {"non_field_errors": ["Too late to place bet, events closed."]}
            )
        return game


class BetItemReadSerializer(BetItemSerializer):
    game = GameInstanceSerializer(read_only=True)


class BetSerializer(serializers.ModelSerializer):
    bet_items = BetItemSerializer(many=True, required=True)
    owner = UserSerializer(
        default=serializers.CreateOnlyDefault(serializers.CurrentUserDefault()),
        read_only=True,
    )

    def get_fields(self):
        fields_to_exclude = [
            "cancelled_by",
            "redeemed_by",
            "redeemed_at",
            "cancelled_at",
        ]
        fields = super().get_fields()
        for field in fields_to_exclude:
            fields.pop(field)
        return fields

    class Meta:
        model = Bet
        fields = "__all__"
        read_only_fields = ["id", "status", "owner", "shop", "created_at", "updated_at"]

    def create(self, validated_data):
        user = self.context["request"].user
        shop = user.shop
        bet = Bet.objects.create(shop=shop, owner=user)
        game_rule = {}
        # if there are bet items update game rule
        if len(validated_data["bet_items"]) > 0:
            bet_item = validated_data["bet_items"][0]
            game_states = GameState.objects.filter(
                shop=bet.shop, game=bet_item["game"].game
            ).select_related("game_rule")[:1]
            game_rule = game_states[0].game_rule.rule
        for bet_item in validated_data["bet_items"]:
            bet_item["bet"] = bet
            # validate min and max stake with shop
            if (
                float(bet_item["stake"]) < shop.min_stake
                or float(bet_item["stake"]) > shop.max_stake  # noqa
            ):
                raise serializers.ValidationError(
                    {"non_field_errors": ["You have provided invalid stake amount."]}
                )
            # get odd based on game
            bet_item["odd"] = get_market_odd(
                market=bet_item["market"],
                picks=bet_item["picks"],
                game_name=bet_item["game"].game.name,
                game_rule=game_rule,
            )

            BetItem.objects.create(**bet_item)
        return bet


class BetReadSerializer(BetSerializer):
    bet_items = BetItemReadSerializer(many=True, required=True)
    now = serializers.SerializerMethodField("get_now", read_only=True)

    def get_now(self, data):
        now = datetime.now(tz=timezone.utc).isoformat()
        return now


class CancelBetSerializer(BetReadSerializer):
    def update(self, instance, validated_data):
        user = self.context["request"].user
        # validate
        if instance.status != "PENDING":
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        f"Bet ticket has already been {instance.status.lower()}."
                    ]
                }
            )
        bet_items = BetItem.objects.filter(bet=instance)
        for bet_item in bet_items:
            game = bet_item.game
            if game.status != "OPEN":
                raise serializers.ValidationError(
                    {"non_field_errors": ["Too late to cancel, events started."]}
                )
        now = timezone.now()
        instance.cancelled_at = now
        instance.cancelled_by = user
        instance.status = "CANCELLED"
        instance.save()
        return instance


class RedeemBetSerializer(BetReadSerializer):
    def update(self, instance, validated_data):
        user = self.context["request"].user
        if instance.status != "PENDING":
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        f"Bet ticket has already been {instance.status.lower()}."
                    ]
                }
            )
        bet_items = BetItem.objects.filter(bet=instance)
        for bet_item in bet_items:
            game = bet_item.game
            if game.status != "CLOSED":
                raise serializers.ValidationError(
                    {
                        "non_field_errors": [
                            "Partial redemption of a betslip is not allowed. Please wait for all events to result before attempting to redeem bets."  # noqa
                        ]
                    }
                )
        now = timezone.now()
        instance.redeemed_at = now
        instance.redeemed_by = user
        instance.status = "REDEEMED"
        instance.save()
        # update balance
        return instance
