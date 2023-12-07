from django.core.management.base import BaseCommand
from django_celery_beat.models import IntervalSchedule, PeriodicTask
from game import game_constants


def create_handler(every):
    interval, _ = IntervalSchedule.objects.get_or_create(
        every=every, period=IntervalSchedule.SECONDS
    )
    PeriodicTask.objects.create(
        interval=interval,
        name="game_instance_handler",
        task="game.tasks.manage_keno",
    )


class Command(BaseCommand):
    help = "Creates a celery beat background task"

    def handle(self, *args, **options):
        game_handler = PeriodicTask.objects.filter(name="game_instance_handler")
        cdm = game_constants.KENO_CDM
        every = (cdm * 60) - 5
        if not game_handler.exists():
            create_handler(every)
        # if cdm has been changed delete old handler and create a new one
        elif game_handler[0].interval.every != every:
            game_handler[0].delete()
            create_handler(every)
