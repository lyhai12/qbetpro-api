from django.core.management.base import BaseCommand
from game import tasks


class Command(BaseCommand):
    help = "Creates a celery background task"

    def handle(self, *args, **options):
        tasks.manage_keno.delay()
