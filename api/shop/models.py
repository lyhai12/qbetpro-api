from datetime import datetime, time, timedelta

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q, Sum


class Shop(models.Model):
    name = models.CharField(null=False, blank=True, unique=True)
    min_stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    max_stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    deposit = models.DecimalField(
        default=0, decimal_places=2, max_digits=10, blank=False, null=False
    )
    min_retaintion = models.IntegerField(
        blank=False,
        null=False,
        default=10,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    max_retaintion = models.IntegerField(
        blank=False,
        null=False,
        default=20,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    duration = models.CharField(
        default="daily",
        max_length=10,
        choices=[
            ["hourly", "hourly"],
            ["daily", "daily"],
            ["weekly", "weekly"],
            ["monthly", "monthly"],
        ],
        null=False,
        blank=False,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def balance(self):
        today = datetime.now().date()
        tomorrow = today + timedelta(1)
        today_start = datetime.combine(today, time())
        today_end = datetime.combine(tomorrow, time())
        # all bet items staked today minus
        # all bet items redeemed today
        from bet.models import BetItem

        total_stake = (
            BetItem.objects.filter(bet__shop__id=self.id)
            .filter(created_at__lte=today_end, created_at__gte=today_start)
            .filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
            .aggregate(Sum("stake"))["stake__sum"]
        )
        total_stake = total_stake if total_stake is not None else 0
        redeemed = (
            BetItem.objects.filter(bet__shop__id=self.id)
            .filter(created_at__lte=today_end, created_at__gte=today_start)
            .filter(bet__status="REDEEMED")
            .aggregate(Sum("win"))["win__sum"]
        )
        redeemed = redeemed if redeemed is not None else 0

        balance = total_stake - redeemed
        return balance


class Jackpot(models.Model):
    amount = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    accessed_at = models.DateTimeField(blank=False, null=True)
    is_accessed = models.BooleanField(default=False)
    shop = models.ForeignKey(
        to=Shop,
        related_name="jackpots",
        on_delete=models.PROTECT,
        null=False,
        blank=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Deposit(models.Model):
    amount = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    type = models.CharField(
        max_length=10,
        default="deposit",
        blank=False,
        null=False,
        choices=[["jackpot", "jackpot"], ["deposit", "deposit"]],
    )
    shop = models.ForeignKey(
        to=Shop,
        related_name="deposits",
        on_delete=models.PROTECT,
        null=False,
        blank=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
