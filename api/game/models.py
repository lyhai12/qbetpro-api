from django.db import models


class Game(models.Model):
    name = models.CharField(max_length=50, blank=False, null=False, unique=True)
    icon = models.CharField(max_length=100, blank=False, null=False, unique=True)
    games_today = models.IntegerField(default=0, null=False, blank=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GameInstance(models.Model):
    game = models.ForeignKey(
        to=Game, related_name="game_instances", on_delete=models.PROTECT
    )
    game_number = models.IntegerField(null=False, blank=False)
    status = models.CharField(
        max_length=10, choices=[["OPEN", "OPEN"], ["CLOSED", "CLOSED"]], default="OPEN"
    )
    result = models.CharField(max_length=100, null=False, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
