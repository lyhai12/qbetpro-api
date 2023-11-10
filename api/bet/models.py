from django.db import models
from game.models import GameInstance
from shop.models import Shop


class Bet(models.Model):
    shop = models.ForeignKey(to=Shop, related_name="bets", on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class BetItem(models.Model):
    market = models.CharField(max_length=20, null=False, blank=False)
    stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    picks = models.CharField(max_length=50, null=False, blank=False)
    odd = models.DecimalField(blank=False, null=False, decimal_places=2, max_digits=6)
    game = models.ForeignKey(
        to=GameInstance, related_name="bet_items", on_delete=models.PROTECT
    )
    bet = models.ForeignKey(to=Bet, related_name="bet_items", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Cancellation(models.Model):
    bet = models.ForeignKey(
        to=Bet, related_name="cancellations", on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Redeem(models.Model):
    bet = models.ForeignKey(to=Bet, related_name="redeems", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
