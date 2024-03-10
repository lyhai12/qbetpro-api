from common.constants import REGIONS, SHOP_COMISSION
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


def current_datetime():
    return timezone.now()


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
    contact_name = models.CharField(
        max_length=50,
        null=False,
        blank=False,
    )
    contact_email = models.CharField(max_length=100, null=True, blank=False)
    contact_phone = models.CharField(
        max_length=20,
        null=False,
        blank=False,
    )
    region = models.CharField(
        max_length=25,
        null=False,
        blank=False,
    )
    region = models.CharField(
        max_length=25,
        choices=[[r, r] for r in REGIONS],
        null=False,
        blank=False,
    )
    commission = models.IntegerField(
        blank=False,
        null=False,
        default=SHOP_COMISSION,
        validators=[MinValueValidator(15), MaxValueValidator(100)],
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Jackpot(models.Model):
    amount = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    accessed_at = models.DateTimeField(blank=False, null=True)
    is_active = models.BooleanField(default=True)
    shop = models.ForeignKey(
        to=Shop,
        related_name="jackpots",
        on_delete=models.CASCADE,
        null=False,
        blank=False,
    )
    type = models.CharField(
        max_length=10,
        choices=[["system", "system"], ["user", "user"]],
        default="system",
        null=False,
        blank=False,
    )
    activation_time = models.DateTimeField(default=current_datetime)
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
