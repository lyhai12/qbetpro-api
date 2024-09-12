import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from celery.schedules import crontab  # noqa
from django.conf import settings  # noqa
from game import game_constants  # noqa
from tenant_schemas_celery.app import CeleryApp as TenantAwareCeleryApp  # noqa

GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))

app = TenantAwareCeleryApp()
app.config_from_object("django.conf:settings")
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)


app.conf.beat_schedule = {
    "update-games": {
        "task": "game.tasks.update_games",
        "schedule": (game_constants.KENO_CDM * 60) - 1,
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
