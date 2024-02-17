import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from django.conf import settings
from game import game_constants
from tenant_schemas_celery.app import CeleryApp as TenantAwareCeleryApp

app = TenantAwareCeleryApp()
app.config_from_object("django.conf:settings")
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)


app.conf.beat_schedule = {
    "keno-games": {
        "task": "game.tasks.manage_keno",
        "schedule": (game_constants.KENO_CDM * 60) - 1,
    },
    "sytem-jackpots": {
        "task": "game.tasks.async_seed_system_jackpot",
        "schedule": (3600),
    }
}
