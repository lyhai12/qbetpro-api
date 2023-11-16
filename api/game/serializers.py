from rest_framework import serializers

from .models import Game, GameInstance


class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = "__all__"

    def validate_name(self, name):
        pass


class GameInstanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameInstance
        fields = "__all__"
        read_only_fields = ["status", "result"]
