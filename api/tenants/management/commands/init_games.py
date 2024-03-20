from django.core.management.base import BaseCommand
from game.game_constants import GAMES
from game.models import Game


class Command(BaseCommand):
    help = "Creates seed games for tenants"

    def handle(self, *args, **options):
        for game_name in GAMES:
            # check if game exists and create geame
            if not Game.objects.filter(name=game_name).exists():
                Game.objects.create(
                    name=game_name, icon=f"http://localhost/media/{game_name}.icon"
                )
