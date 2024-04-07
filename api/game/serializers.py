from rest_framework import serializers

from .models import Game, GameInstance, GameRule, GameState


class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = "__all__"

    def validate_name(self, name):
        pass


class GameInstanceSerializer(serializers.ModelSerializer):
    game = serializers.SlugRelatedField(queryset=Game.objects.all(), slug_field="name")

    class Meta:
        model = GameInstance
        fields = "__all__"
        read_only_fields = [
            "id",
            "game",
            "shop",
            "game_number",
            "status",
            "jackpot",
            "result",
            "created_at",
            "updated_at",
            "result_timestamp",
        ]


class GameRuleSerializer(serializers.ModelSerializer):
    game = serializers.SlugRelatedField(queryset=Game.objects.all(), slug_field="name")

    class Meta:
        model = GameRule
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class GameStateSerializer(serializers.ModelSerializer):
    game_rule = serializers.SlugRelatedField(
        queryset=GameRule.objects.all(), slug_field="name"
    )
    game = serializers.SlugRelatedField(queryset=Game.objects.all(), slug_field="name")

    class Meta:
        model = GameState
        fields = "__all__"
        read_only_fields = [
            "id",
            "game",
            "shop",
            "wait_index",
            "streak_count",
            "streak_activation_point",
            "streak_amount",
            "saving",
            "avg_bets_count",
            "max_bets_count",
            "avg_bets_stake",
            "created_at",
            "updated_at",
        ]
