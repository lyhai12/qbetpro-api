import json
import os
import re
from datetime import datetime, time, timedelta

from bet.models import Bet, BetItem
from config.settings import BASE_DIR
from django.conf import settings
from django.db.models import Sum
from game.tasks import create_sys_jackpot
from rest_framework import serializers
from users.models import User

from .models import Jackpot, Shop

keno_odds_path = os.path.join(BASE_DIR, "game/keno_odds.json")
with open(keno_odds_path, "r") as file:
    raw = file.read()
    keno_odds = json.loads(raw)

odds = set()
for k, v in keno_odds["Win"].items():
    odds.add(v[k])


class ShopSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        min_r = attrs.get("min_retaintion")
        max_r = attrs.get("max_retaintion")
        if not min_r < max_r:
            raise serializers.ValidationError(
                {"non_field_errors": ["min retaintion value must be less than max."]},
            )

        return super().validate(attrs)

    def validate_name(self, value):
        if not re.match("^[a-z0-9]*$", value):
            raise serializers.ValidationError(
                {
                    "name": [
                        "Shop name should only contain alphanumeric lower-case characters."
                    ]
                },
            )
        return value

    class Meta:
        model = Shop
        fields = "__all__"

    def create(self, validated_data):
        tenant = self.context["request"].tenant
        instance = super().create(validated_data)
        # create system jackpots for newly created shops
        create_sys_jackpot.delay(shop_id=instance.id, tenant=tenant.schema_name)
        return instance


class GetShopSerializer(ShopSerializer):
    summary = serializers.SerializerMethodField("get_summary", read_only=True)

    def get_summary(self, shop: Shop):
        date_format = settings.DATE_FORMAT
        params = self.context["request"].query_params

        today = datetime.now().date()
        tomorrow = today + timedelta(1)
        start = datetime.combine(today, time())
        end = datetime.combine(tomorrow, time())
        from_date = params.get("from", None)
        to_date = params.get("to", None)

        if from_date is not None and to_date is not None:
            start = datetime.strptime(from_date, date_format)
            end = datetime.strptime(to_date, date_format)

        start_balance = 0
        deposits = 0
        withdraws = 0
        qs = BetItem.objects.filter(bet__shop=shop)
        bets = qs.filter(created_at__lte=end, created_at__gte=start).aggregate(
            Sum("stake")
        )["stake__sum"]
        bets = bets if bets is not None else 0
        cancellations = qs.filter(
            bet__cancelled_at__lte=end,
            bet__cancelled_at__gte=start,
            bet__status="CANCELLED",
        ).aggregate(Sum("stake"))["stake__sum"]
        cancellations = cancellations if cancellations is not None else 0
        redeemed = qs.filter(
            bet__redeemed_at__lte=end,
            bet__redeemed_at__gte=start,
            bet__status="REDEEMED",
        ).aggregate(Sum("win"))["win__sum"]
        redeemed = redeemed if redeemed is not None else 0
        unclaimed = qs.filter(
            created_at__lte=end,
            created_at__gte=start,
            bet__status="PENDING",
        ).aggregate(Sum("win"))["win__sum"]
        unclaimed = unclaimed if unclaimed is not None else 0

        end_balance = bets - cancellations - redeemed
        res = {
            "from": start.strftime(date_format),
            "to": end.strftime(date_format),
            "start_balance": "{:.2f}".format(start_balance),
            "deposits": "{:.2f}".format(deposits),
            "bets": "{:.2f}".format(bets),
            "cancellations": "{:.2f}".format(cancellations),
            "redeemed": "{:.2f}".format(redeemed),
            "withdraws": "{:.2f}".format(withdraws),
            "end_balance": "{:.2f}".format(end_balance),
            "unclaimed": "{:.2f}".format(unclaimed),
        }
        return res


class SummarySerializer(serializers.ModelSerializer):
    summary = serializers.SerializerMethodField("get_summary", read_only=True)

    class Meta:
        model = User
        fields = ["summary"]

    def get_summary(self, data):
        date_format = settings.DATE_FORMAT
        params = self.context["request"].query_params

        today = datetime.now().date()
        tomorrow = today + timedelta(1)
        start = datetime.combine(today, time())
        end = datetime.combine(tomorrow, time())
        from_date = params.get("from", None)
        to_date = params.get("to", None)

        if from_date is not None and to_date is not None:
            start = datetime.strptime(from_date, date_format)
            end = datetime.strptime(to_date, date_format)

        start_balance = 0
        deposits = 0
        withdraws = 0
        qs = BetItem.objects.all()
        bets = qs.filter(
            created_at__lte=end,
            created_at__gte=start,
            bet__owner=data,
        ).aggregate(Sum("stake"))["stake__sum"]
        bets = bets if bets is not None else 0
        cancellations = qs.filter(
            bet__cancelled_by=data,
            bet__cancelled_at__lte=end,
            bet__cancelled_at__gte=start,
            bet__status="CANCELLED",
        ).aggregate(Sum("stake"))["stake__sum"]
        cancellations = cancellations if cancellations is not None else 0
        redeemed = qs.filter(
            bet__redeemed_by=data,
            bet__redeemed_at__lte=end,
            bet__redeemed_at__gte=start,
            bet__status="REDEEMED",
        ).aggregate(Sum("win"))["win__sum"]
        redeemed = redeemed if redeemed is not None else 0
        unclaimed = qs.filter(
            created_at__lte=end,
            created_at__gte=start,
            bet__owner=data,
            bet__status="PENDING",
        ).aggregate(Sum("win"))["win__sum"]
        unclaimed = unclaimed if unclaimed is not None else 0

        end_balance = bets - cancellations - redeemed
        res = {
            "username": data.username,
            "from": start.strftime(date_format),
            "to": end.strftime(date_format),
            "start_balance": "{:.2f}".format(start_balance),
            "deposits": "{:.2f}".format(deposits),
            "bets": "{:.2f}".format(bets),
            "cancellations": "{:.2f}".format(cancellations),
            "redeemed": "{:.2f}".format(redeemed),
            "withdraws": "{:.2f}".format(withdraws),
            "end_balance": "{:.2f}".format(end_balance),
            "unclaimed": "{:.2f}".format(unclaimed),
        }
        return res


class RecallBetSerializer(serializers.ModelSerializer):
    username = serializers.SerializerMethodField("get_username", read_only=True)
    stake = serializers.SerializerMethodField("get_stake", read_only=True)
    description = serializers.SerializerMethodField("get_desc", read_only=True)

    class Meta:
        model = Bet
        fields = [
            "id",
            "stake",
            "username",
            "description",
            "created_at",
        ]
        read_only_fields = ["win", "bet"]

    def get_username(self, data):
        return data.owner.username

    def get_stake(self, data):
        stake = BetItem.objects.filter(bet=data).aggregate(Sum("stake"))["stake__sum"]
        stake = stake if stake is not None else 0
        return "{:.2f}".format(stake)

    def get_desc(self, data):
        name = ""
        game_number = ""
        if data.bet_items.first() is not None:
            game_instance = data.bet_items.first().game
            game_number = game_instance.game_number
            name = game_instance.game.name
        return f"Single, {name}-{game_number}"


class JackpotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Jackpot
        fields = "__all__"
        read_only_fields = [
            "id",
            "shop",
            "is_accessed",
            "accessed_at",
            "type",
            "created_at",
            "updated_at",
        ]

    def validate_amount(self, amount):
        # check if amount is divisible by keno odds
        for odd in odds:
            if float(amount) % odd == 0:
                return amount
        raise serializers.ValidationError(
            {
                "amount": [
                    "Invalid amount. amount should be divisble by one of the odds."
                ]
            },
        )

    def create(self, validated_data):
        shop_id = self.context.get("request").parser_context.get("kwargs").get("shop")
        shop = Shop.objects.get(pk=shop_id)
        validated_data["shop"] = shop
        validated_data["type"] = "user"
        return super().create(validated_data)
