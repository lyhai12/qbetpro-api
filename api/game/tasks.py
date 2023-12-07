from config.celery import app
from django_tenants.utils import get_tenant_model, tenant_context
from game.models import Game

from .utils import init_keno_games, update_bets


@app.task
def manage_keno(**args):
    # for every tenant
    for tenant in (
        get_tenant_model().objects.exclude(schema_name="public").filter(is_ready=True)
    ):
        with tenant_context(tenant):
            # if keno game exists
            if Game.objects.filter(name="keno").exists():
                init_keno_games()


@app.task
def async_update_bets(**args):
    update_bets(args["args"][0])
