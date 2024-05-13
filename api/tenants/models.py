from django.core.management import call_command
from django.db import connection, models
from django_tenants.models import DomainMixin, TenantMixin
from django_tenants.signals import post_schema_sync
from django_tenants.utils import tenant_context
from game.models import Game, GameRule
from rest_framework import serializers
from users.models import Role, User


class Tenant(TenantMixin):
    name = models.CharField(max_length=25, blank=False, null=False, unique=True)
    admin_username = models.CharField(max_length=25, blank=False, null=False)
    admin_email = models.EmailField(max_length=50, blank=False, null=False)
    admin_password = models.CharField(max_length=25, blank=False, null=False)
    is_active = models.BooleanField(default=True)
    is_ready = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    auto_create_schema = True
    auto_drop_schema = True

    def delete(self, force_drop=False, *args, **kwargs):
        if self.schema_name == "public":
            raise serializers.ValidationError(
                {"non_field_errors": ["Public schema can not be deleted."]},
            )
        return super().delete(force_drop, *args, **kwargs)


class Domain(DomainMixin):
    pass


class AllTenantUser(models.Model):
    username = models.CharField(max_length=50, null=False, blank=False, unique=True)
    tenant = models.ForeignKey(
        to=Tenant,
        on_delete=models.CASCADE,
        null=False,
        blank=False,
        related_name="users",
    )


def init_games():
    public_tenant = Tenant.objects.get(schema_name="public")
    with tenant_context(public_tenant):
        p_games = list(Game.objects.filter(is_active=True))
    for p_game in p_games:
        game, _ = Game.objects.get_or_create(
            name=p_game.name,
            icon=p_game.icon,
            init_number=p_game.init_number,
        )
        with tenant_context(public_tenant):
            game_rules = list(GameRule.objects.filter(game__name=game.name))
        for game_rule in game_rules:
            try:
                GameRule.objects.create(
                    game=game, rule=game_rule.rule, name=game_rule.name
                )
            except Exception:
                pass


# initialize tenant data after creation
def init_tenant(sender, tenant, **kwargs):
    if tenant.schema_name != "public":
        call_command(
            "tenant_command", "init_permissions", schema_name=tenant.schema_name
        )
        with tenant_context(tenant):
            # init games
            init_games()
            # init superuser
            role = Role.objects.get(name="admin")
            User.objects.create_user(
                username=tenant.admin_username,
                email=tenant.admin_email,
                password=tenant.admin_password,
                role=role,
            )
            # init bet id to: 6810220
            with connection.cursor() as cursor:
                cursor.execute(
                    "ALTER SEQUENCE bet_bet_id_seq RESTART WITH 53389454358948"
                )
    # ready identifier to track tenant status
    tenant.is_ready = True
    tenant.save()


post_schema_sync.connect(init_tenant, sender=TenantMixin)
