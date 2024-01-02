import json
import os

from auths.models import Permission
from auths.modules import Modules
from config.settings import BASE_DIR
from django.core.management.base import BaseCommand
from django_tenants.utils import tenant_context
from tenants.models import Tenant
from users.models import Role

seed_perms_path = os.path.join(
    BASE_DIR, "auths/management/commands/seed_permissions.json"
)
with open(seed_perms_path, "r") as file:
    raw = file.read()
    seed_perms = json.loads(raw)


def update_permissions():
    # iterate through roles and update
    for role in seed_perms["roles"]:
        Role.objects.update_or_create(name=role, is_immutable=True)

    # update or create permissions
    for role in seed_perms["ultimate_roles"]:
        role = Role.objects.get(name=role)
        for module in Modules:
            Permission.objects.update_or_create(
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
        access = {}
        for a in permission["access"]:
            access[a] = True
        Permission.objects.update_or_create(
            **access, role=role, module=module, is_immutable=True
        )


class Command(BaseCommand):
    help = "Updates or creates seed roles and permissions"

    def handle(self, *args, **options):
        # for every tenannt update permissions
        tenants = Tenant.objects.all()
        for tenant in tenants:
            if tenant.schema_name == "public":
                continue
            with tenant_context(tenant):
                update_permissions()
