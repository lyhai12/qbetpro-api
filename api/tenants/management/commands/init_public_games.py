import json
import os

from django.conf import settings
from django.core.management.base import BaseCommand
from game.game_constants import GAME_INIT_NUMS, GAMES
from game.models import Game, GameRule


def load_game_rules(game_name: str) -> list:
    path = f"{settings.BASE_DIR}/game/rules/{game_name}"
    files = os.listdir(path)
    game_rules = []
    for file_name in files:
        rule_name = file_name.split(".json")[0]
        with open(f"{path}/{file_name}", "r") as file:
            raw = file.read()
            rule = json.loads(raw)
            game_rules.append({"rule": rule, "name": f"{game_name}_{rule_name}"})
    return game_rules


class Command(BaseCommand):
    help = "Creates seed games for tenants"

    def handle(self, *args, **options):
        for game_name in GAMES:
            game = Game.objects.filter(name=game_name).first()
            if game is None:
                game = Game.objects.create(
                    name=game_name,
                    icon=f"http://localhost/media/{game_name}.icon",
                    init_number=GAME_INIT_NUMS[game_name],
                )
            game_rules = load_game_rules(game_name=game_name)
            for game_rule in game_rules:
                try:
                    GameRule.objects.create(
                        game=game, rule=game_rule["rule"], name=game_rule["name"]
                    )
                except Exception:
                    pass
