from game.game_constants import RACING_GAMES
from game.racing.utils import create_game_instances, update_game_instances
from game.validators.rule_validators import validate_keno_rule, validate_spin_rule
from rest_framework import serializers
from shop.models import Shop

from .models import Game, GameInstance, GameRule, GameState


class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = "__all__"

    def validate_name(self, name):
        pass


class GameInstanceSerializer(serializers.ModelSerializer):
    game = serializers.SlugRelatedField(queryset=Game.objects.all(), slug_field="name")
    event_id = serializers.CharField(required=True)

    class Meta:
        model = GameInstance
        fields = "__all__"
        read_only_fields = [
            "id",
            "shop",
            "jackpot",
            "created_at",
            "updated_at",
            "result_timestamp",
        ]

    def validate(self, attrs):
        # allow creating game instances for public tenant only
        request = self.context.get("request")
        tenant = request.tenant
        if tenant.schema_name != "public":
            raise serializers.ValidationError(
                {"non_field_errors": ["Can not create game instance for this tenant."]},
                code=400,
            )
        # check if game is in racing games
        if attrs["game"].name not in RACING_GAMES:
            raise serializers.ValidationError(
                {"non_field_errors": ["Can only create/update racing game instances."]},
                code=400,
            )
        return super().validate(attrs)

    def create(self, validated_data):
        # check if the event id already exists
        if GameInstance.objects.filter(event_id=validated_data["event_id"]).exists():
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        "Duplicate game instances are not allowed. Please, check the event id."
                    ]
                },
                code=400,
            )
        # get public shop
        public_shop = Shop.objects.get(name="public")
        validated_data["shop"] = public_shop
        instance = super().create(validated_data)
        create_game_instances(game_instance=instance)
        return instance

    def update(self, instance, validated_data):
        new_instance = super().update(instance, validated_data)
        is_result_changed = instance.result != new_instance.result
        update_game_instances(
            game_instance=instance, is_result_changed=is_result_changed
        )
        return new_instance


class GameRuleSerializer(serializers.ModelSerializer):
    game = serializers.SlugRelatedField(queryset=Game.objects.all(), slug_field="name")

    def validate(self, attrs):
        if attrs["game"].name == "keno" or attrs["game"].name == "redkeno":
            validate_keno_rule(attrs["rule"])
        elif attrs["game"].name == "spin":
            validate_spin_rule(attrs["rule"])
        return super().validate(attrs)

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

    def create(self, validated_data):
        shop = validated_data["shop"]
        game = validated_data["game"]
        if GameState.objects.filter(shop=shop, game=game).exists():
            raise serializers.ValidationError(
                {"non_field_errors": ["Game state already exists."]}, code=400
            )
        init_number = validated_data.get("init_number", None)
        if init_number is None or init_number == 0:
            init_number = game.init_number
            validated_data["init_number"] = init_number
        # game_rule = GameRule.objects.get(name=f"{game.name}_default")
        # validated_data["game_rule"] = game_rule
        return super().create(validated_data)
