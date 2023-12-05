import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from tenants.models import AllTenantUser, Tenant
from users.models import Role


class Command(BaseCommand):
    help = "Creates an admin user non-interactively if it doesn't exist"

    def add_arguments(self, parser):
        parser.add_argument("--username", help="Admin's username")
        parser.add_argument("--email", help="Admin's email")
        parser.add_argument("--password", help="Admin's password")
        parser.add_argument(
            "--no-input", help="Read options from the environment", action="store_true"
        )

    def handle(self, *args, **options):
        User = get_user_model()

        if options["no_input"]:
            options["username"] = os.environ.get("SUPERUSER_USERNAME")
            options["email"] = os.environ.get("SUPERUSER_EMAIL")
            options["password"] = os.environ.get("SUPERUSER_PASSWORD")

        if not User.objects.filter(username=options["username"]).exists():
            tenant = Tenant.objects.get(schema_name="public")
            # ensure the username is listed on all tenant users
            AllTenantUser.objects.create(username=options["username"], tenant=tenant)
            admin = Role.objects.get(name="admin")
            User.objects.create_superuser(
                username=options["username"],
                email=options["email"],
                password=options["password"],
                role=admin,
            )
