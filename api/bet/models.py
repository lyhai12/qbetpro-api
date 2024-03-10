from django.db import models
from game.models import GameInstance
from shop.models import Shop
from users.models import User


class Bet(models.Model):
    shop = models.ForeignKey(
        to=Shop, related_name="bets", on_delete=models.CASCADE, null=False, blank=False
    )
    status = models.CharField(
        blank=False,
        null=False,
        default="PENDING",
        choices=[
            ["PENDING", "PENDING"],
            ["CANCELLED", "CANCELLED"],
            ["REDEEMED", "REDEEMED"],
        ],
    )
    owner = models.ForeignKey(
        to=User, related_name="bets", on_delete=models.SET_NULL, null=True, blank=False
    )
    redeemed_by = models.ForeignKey(
        to=User, related_name="redeems", on_delete=models.SET_NULL, null=True
    )
    redeemed_at = models.DateTimeField(null=True, blank=False)
    cancelled_by = models.ForeignKey(
        to=User, related_name="cancelles", on_delete=models.SET_NULL, null=True
    )
    cancelled_at = models.DateTimeField(null=True, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class BetItem(models.Model):
    market = models.CharField(
        max_length=20,
        null=False,
        blank=False,
        choices=[["Win", "Win"], ["Heads and Tails", "Heads and Tails"]],
    )
    stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    picks = models.CharField(max_length=50, null=False, blank=False)
    odd = models.DecimalField(blank=False, null=False, decimal_places=2, max_digits=6)
    win = models.DecimalField(
        blank=False, null=False, max_digits=10, decimal_places=2, default=0
    )
    is_win_updated = models.BooleanField(default=False, null=False, blank=False)
    game = models.ForeignKey(
        to=GameInstance, related_name="bet_items", on_delete=models.CASCADE
    )
    bet = models.ForeignKey(to=Bet, related_name="bet_items", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
