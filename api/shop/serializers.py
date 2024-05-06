import re
from datetime import datetime, time, timedelta

from bet.models import Bet, BetItem
from django.conf import settings
from django.db.models import Sum
from rest_framework import serializers
from users.models import User

from .models import Jackpot, Shop


class ShopSerializer(serializers.ModelSerializer):
    agent = serializers.SlugRelatedField(
        queryset=User.objects.all(), slug_field="username"
    )

    def validate(self, attrs):
        min_r = attrs.get("min_retaintion")
        max_r = attrs.get("max_retaintion")
        if min_r is not None and max_r is not None:
            if not min_r < max_r:
                raise serializers.ValidationError(
                    {
                        "non_field_errors": [
                            "min retaintion value must be less than max."
                        ]
                    },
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
        instance = super().create(validated_data)
        return instance

    def update(self, instance, validated_data):
        # if is_active is changed from true -> false
        if validated_data["is_active"] is False and instance.is_active is True:
            User.objects.filter(shop=instance).update(is_active=False)
        # if is_active is changed from false -> true
        if validated_data["is_active"] is True and instance.is_active is False:
            User.objects.filter(shop=instance).update(is_active=True)
        return super().update(instance, validated_data)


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
            "created_at",
            "updated_at",
        ]

    def validate_amount(self, amount):
        # check if amount is divisible by keno odds
        return amount

    # no validation for now
    # for odd in odds:
    #     if float(amount) % odd == 0:
    #         return amount
    # raise serializers.ValidationError(
    #     {
    #         "amount": [
    #             "Invalid amount. amount should be divisble by one of the odds."
    #         ]
    #     },
    # )

    def create(self, validated_data):
        shop_id = self.context.get("request").parser_context.get("kwargs").get("shop")
        shop = Shop.objects.get(pk=shop_id)
        validated_data["shop"] = shop
        return super().create(validated_data)


class ReportSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField()
    username = serializers.CharField()
    stakes = serializers.DecimalField(decimal_places=2, max_digits=10)
    stake_count = serializers.IntegerField()
    slip_count = serializers.IntegerField()
    wins = serializers.DecimalField(decimal_places=2, max_digits=10)
    win_count = serializers.IntegerField()
    cancellations = serializers.DecimalField(decimal_places=2, max_digits=10)
    cancellation_count = serializers.IntegerField()
    redeemed = serializers.DecimalField(decimal_places=2, max_digits=10)
    redeemed_count = serializers.IntegerField()
    unclaimed = serializers.DecimalField(decimal_places=2, max_digits=10)
    end_balance = serializers.DecimalField(decimal_places=2, max_digits=10)

    class Meta:
        model = User
        fields = [
            "shop_name",
            "username",
            "stakes",
            "stake_count",
            "slip_count",
            "wins",
            "win_count",
            "cancellations",
            "cancellation_count",
            "redeemed",
            "redeemed_count",
            "unclaimed",
            "end_balance",
        ]
