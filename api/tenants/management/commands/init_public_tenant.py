import os

from django.conf import settings
from django.core.management.base import BaseCommand
from tenants.models import Domain, Tenant


class Command(BaseCommand):
    help = "Creates public tenant"

    def handle(self, *args, **options):
        # create tenant data
        if not Tenant.objects.filter(schema_name="public").exists():
            username = os.environ.get("SUPERUSER_USERNAME")
            email = os.environ.get("SUPERUSER_EMAIL")
            password = os.environ.get("SUPERUSER_PASSWORD")
            tenant = Tenant.objects.create(
                schema_name="public",
                name="public",
                admin_username=username,
                admin_email=email,
                admin_password=password,
            )
            Domain.objects.create(
                tenant=tenant, domain=settings.HOSTNAME, is_primary=True
            )
