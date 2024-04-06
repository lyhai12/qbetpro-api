from django.core.management.base import BaseCommand
from django_tenants.utils import tenant_context
from game.models import Game, GameRule
from tenants.models import Tenant


class Command(BaseCommand):
    help = "Updates game and rules"

    def handle(self, *args, **options):
        public_tenant = Tenant.objects.get(schema_name="public")
        tenants = Tenant.objects.exclude(schema_name="public").filter(is_ready=True)
        for tenant in tenants:
            with tenant_context(tenant):
                games = Game.objects.all()
                for game in games:
                    with tenant_context(public_tenant):
                        game_rules = list(GameRule.objects.filter(game__name=game.name))
                    for game_rule in game_rules:
                        try:
                            GameRule.objects.create(
                                game=game, rule=game_rule.rule, name=game_rule.name
                            )
                        except Exception:
                            pass
