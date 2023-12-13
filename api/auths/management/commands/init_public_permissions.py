import json
import os

from auths.models import Permission
from auths.modules import AdminModules
from config.settings import BASE_DIR
from django.core.management.base import BaseCommand
from users.models import Role

seed_perms_path = os.path.join(
    BASE_DIR, "auths/management/commands/seed_public_permissions.json"
)
with open(seed_perms_path, "r") as file:
    raw = file.read()
    seed_perms = json.loads(raw)


class Command(BaseCommand):
    help = "Creates seed roles and permissions"

    def handle(self, *args, **options):
        # iterate through roles create immutable roles
        for role in seed_perms["roles"]:
            if not Role.objects.filter(name=role).exists():
                Role.objects.get_or_create(name=role, is_immutable=True)

        # create all immutable permissons for ultimate roles
        for role in seed_perms["ultimate_roles"]:
            role = Role.objects.get(name=role)
            for module in AdminModules:
                if not Permission.objects.filter(
                    role=role, module=module.value
                ).exists():
                    Permission.objects.get_or_create(
                        role=role,
                        module=module.value,
                        read=True,
                        create=True,
                        update=True,
                        delete=True,
                        is_immutable=True,
                    )

        # iterate through immutable permissions and create access
        for permission in seed_perms["permissions"]:
            role = Role.objects.get(name=permission["role"])
            module = permission["module"]
            if not Permission.objects.filter(role=role, module=module).exists():
                access = {}
                for a in permission["access"]:
                    access[a] = True
                Permission.objects.get_or_create(
                    **access, role=role, module=module, is_immutable=True
                )
