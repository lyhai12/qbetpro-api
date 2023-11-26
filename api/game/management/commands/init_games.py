from django.core.management.base import BaseCommand
from game import tasks
from game.models import Game


class Command(BaseCommand):
    help = "Creates seed games for tenants"

    def handle(self, *args, **options):
        # check if keno game exists and create geame
        if not Game.objects.filter(name="keno").exists():
            Game.objects.create(name="keno", icon="http://localhost/media/keno.icon")
            tasks.manage_keno.delay()
