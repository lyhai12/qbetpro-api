from common import tasks
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Creates a celery background task"

    def handle(self, *args, **options):
        tasks.manage_keno.delay()
