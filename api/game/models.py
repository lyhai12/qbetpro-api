from django.db import models


class Game(models.Model):
    name = models.CharField(max_length=50, blank=False, null=False, unique=True)
    icon = models.CharField(max_length=100, blank=False, null=False, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GameInstance(models.Model):
    game = models.ForeignKey(
        to=Game, related_name="game_instances", on_delete=models.PROTECT
    )
    status = models.CharField(
        max_length=10, choices=[["pending", "pending"], ["complete", "complete"]]
    )
    result = models.CharField(max_length=100, null=False, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
