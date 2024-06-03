from common.constants import GAME_MODES, GAME_PATTERNS
from django.core.validators import MinValueValidator
from django.db import models
from shop.models import Jackpot, Shop


class Game(models.Model):
    name = models.CharField(max_length=50, blank=False, null=False, unique=True)
    icon = models.CharField(max_length=100, blank=False, null=False, unique=True)
    init_number = models.IntegerField(blank=False, null=False)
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
        null=True,
    )
    event_id = models.CharField(max_length=15, null=True, blank=False)
    metadata = models.JSONField(null=True, blank=False)
    created_at = models.DateTimeField(auto_now_add=True, null=False, blank=False)
    updated_at = models.DateTimeField(auto_now=True, null=False, blank=False)
    starts_at = models.DateTimeField(null=True, blank=False)
    ends_at = models.DateTimeField(null=True, blank=False)
    result_timestamp = models.DateTimeField(null=True, blank=False)


class GameRule(models.Model):
    game = models.ForeignKey(
        to=Game, related_name="game_rules", on_delete=models.CASCADE, null=False
    )
    name = models.CharField(max_length=50, null=False, blank=False, unique=True)
    rule = models.JSONField(null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True, null=False, blank=False)
    updated_at = models.DateTimeField(auto_now=True, null=False, blank=False)


class GameState(models.Model):
    game = models.ForeignKey(
        to=Game, related_name="game_states", on_delete=models.CASCADE, null=False
    )
    shop = models.ForeignKey(
        to=Shop, related_name="game_states", on_delete=models.CASCADE, null=False
    )
    game_rule = models.ForeignKey(
        to=GameRule,
        related_name="game_states",
        on_delete=models.PROTECT,
        null=False,
        blank=False,
    )
    wait_index = models.IntegerField(
        default=2, null=False, blank=False, validators=[MinValueValidator(1)]
    )
    round_stake = models.DecimalField(
        default=100,
        blank=False,
        null=False,
        decimal_places=2,
        max_digits=10,
        validators=[MinValueValidator(1)],
    )
    bep_round = models.IntegerField(
        default=3, null=False, blank=False, validators=[MinValueValidator(1)]
    )
    p_index = models.IntegerField(
        default=0, null=False, blank=False, validators=[MinValueValidator(0)]
    )
    pattern = models.CharField(
        default="md_wins",
        choices=[[m, m] for m in GAME_PATTERNS],
        blank=False,
        null=False,
        max_length=15,
    )
    streak_count = models.IntegerField(
        default=0, null=False, blank=False, validators=[MinValueValidator(0)]
    )
    streak_activation_point = models.IntegerField(
        default=3, null=False, blank=False, validators=[MinValueValidator(0)]
    )
    streak_amount = models.DecimalField(
        default=0, blank=False, null=False, decimal_places=2, max_digits=10
    )
    saving = models.DecimalField(
        default=0, blank=False, null=False, decimal_places=2, max_digits=10
    )
    avg_bets_count = models.IntegerField(
        default=0, null=False, blank=False, validators=[MinValueValidator(0)]
    )
    max_bets_count = models.IntegerField(
        default=0, null=False, blank=False, validators=[MinValueValidator(0)]
    )
    avg_bets_stake = models.DecimalField(
        default=0, blank=False, null=False, decimal_places=2, max_digits=10
    )
    max_bets_stake = models.DecimalField(
        default=0, blank=False, null=False, decimal_places=2, max_digits=10
    )
    mode = models.CharField(
        default="quick_wins",
        choices=[[m, m] for m in GAME_MODES],
        blank=False,
        null=False,
        max_length=15,
    )
    init_number = models.IntegerField(blank=False, null=False)
    is_active = models.BooleanField(null=False, default=True)
    created_at = models.DateTimeField(auto_now_add=True, null=False, blank=False)
    updated_at = models.DateTimeField(auto_now=True, null=False, blank=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "shop"], name="unique_game_shop"),
        ]
