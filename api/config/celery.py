import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from celery.schedules import crontab
from django.conf import settings
from game import game_constants
from tenant_schemas_celery.app import CeleryApp as TenantAwareCeleryApp

GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))

app = TenantAwareCeleryApp()
app.config_from_object("django.conf:settings")
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)


app.conf.beat_schedule = {
    "keno-games": {
        "task": "game.tasks.manage_keno",
        "schedule": (game_constants.KENO_CDM * 60) - 1,
    },
    "sytem-jackpots": {
        "task": "game.tasks.seed_system_jackpots",
        "schedule": crontab(hour=0, minute=0),
    },
    "sytem-jackpots-backup": {
        "task": "game.tasks.seed_system_jackpots",
        "schedule": crontab(hour=GAME_BREAK_END_H - 1, minute=0),
    },
    "clear-expired-tokens": {
        "task": "auths.tasks.clear_expired_outstanding_tokens",
        "schedule": crontab(hour=1, minute=0),
    },
    "clear-expired-tokens-backup": {
        "task": "auths.tasks.clear_expired_outstanding_tokens",
        "schedule": crontab(hour=GAME_BREAK_END_H, minute=0),
    },
}
