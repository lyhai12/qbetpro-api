from django.db import models
from shop.models import Jackpot, Shop


class Game(models.Model):
    name = models.CharField(max_length=50, blank=False, null=False, unique=True)
    icon = models.CharField(max_length=100, blank=False, null=False, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GameInstance(models.Model):
    game = models.ForeignKey(
        to=Game, related_name="game_instances", on_delete=models.CASCADE, null=False
    )
    game_number = models.IntegerField(null=False, blank=False)
    status = models.CharField(
        max_length=10, choices=[["OPEN", "OPEN"], ["CLOSED", "CLOSED"]], default="OPEN"
    )
    result = models.CharField(max_length=100, null=False, blank=True, default="")
    shop = models.ForeignKey(
        to=Shop, related_name="game_instances", on_delete=models.CASCADE, null=False
    )
    jackpot = models.ForeignKey(
        to=Jackpot,
        related_name="game_instance",
        on_delete=models.DO_NOTHING,
        null=False,
    )
    created_at = models.DateTimeField(auto_now_add=True, null=False, blank=False)
    updated_at = models.DateTimeField(auto_now=True, null=False, blank=False)
    result_timestamp = models.DateTimeField(null=True, blank=False)
