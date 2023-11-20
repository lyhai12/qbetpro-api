from datetime import datetime, time, timedelta

from django.db import models
from django.db.models import F, Q, Sum


class Shop(models.Model):
    name = models.CharField(null=False, blank=True)
    min_stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    max_stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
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

        try:
            total_stake = (
                BetItem.objects.filter(
                    created_at__lte=today_end, created_at__gte=today_start
                )
                .filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
                .aggregate(Sum("stake"))["stake__sum"]
            )
            redeemed = (
                BetItem.objects.filter(
                    created_at__lte=today_end, created_at__gte=today_start
                )
                .filter(bet__status="REDEEMED")
                .aggregate(Sum("win"))["win__sum"]
            )

            balance = total_stake - redeemed
            return balance
        # handle exceptions when none type errors
        except TypeError:
            return 0
