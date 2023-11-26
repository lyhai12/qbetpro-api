from django.core.management.base import BaseCommand
from django.db.models import Q
from django_tenants.utils import tenant_context
from game import tasks
from game.models import Game
from tenants.models import Tenant


class Command(BaseCommand):
    help = "Creates a celery background task"

    def handle(self, *args, **options):
        # start keno game for all tenants non public tenants
        tenants = Tenant.objects.filter(~Q(schema_name="public"))
        for tenant in tenants:
            with tenant_context(tenant):
                # if keno game exists
                if Game.objects.filter(name="keno").exists():
                    tasks.manage_keno.delay()
