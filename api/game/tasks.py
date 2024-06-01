import os
from datetime import datetime, time, timedelta
from time import sleep

from config.celery import app
from django_tenants.utils import tenant_context
from game.models import Game, GameInstance, GameState
from tenants.models import Tenant

from . import game_constants
from .utils import update_game_instance

GAME_BREAK_START_H = int(os.environ.get("GAME_BREAK_START_H", 19))
GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))


@app.task
def update_games(**kwargs):
    """Iterates through games and dispatchs update task for every tenant"""
    games = game_constants.GAMES
    update_tenants_game.delay(game_name=games[0])  # update keno
    update_tenants_game.delay(game_name=games[1])  # update redkeno
    # delay between games to enable the players bet on different games
    sleep_sec = (game_constants.KENO_CDM * 60) / 2
    sleep(sleep_sec)
    update_tenants_game.delay(game_name=games[2])  # update spin


@app.task
def update_tenants_game(**kwargs):
    # get time and if it's in break hours exit.
    game_name = kwargs["game_name"]
    now = datetime.now()
    break_hour = now.hour
    break_minute = now.minute
    # break = utc+3 between 22 - 6
    if break_hour >= GAME_BREAK_START_H or break_hour < GAME_BREAK_END_H:
        return
    tenants = Tenant.objects.exclude(schema_name="public").filter(is_ready=True)
    # for every tenant that's ready
    for tenant in tenants:
        with tenant_context(tenant):
            # if tenant has no keno game skip
            try:
                game = Game.objects.get(name=game_name)
            except Game.DoesNotExist:
                continue
            # if game is not active skip
            if not game.is_active:
                continue
            # get last game of today
            today = now.date()
            tomorrow = today + timedelta(1)
            start = datetime.combine(today, time())
            end = datetime.combine(tomorrow, time())
            # for every shop run game instance
            g_states = GameState.objects.filter(game=game)
            for g_state in g_states:
                # if game state is not active skip
                if not g_state.is_active:
                    continue
                last_game = GameInstance.objects.filter(
                    shop=g_state.shop,
                    game=game,
                    created_at__lte=end,
                    created_at__gte=start,
                ).order_by("-created_at")[:1]
                # check if last game exists, upadte the result
                # if no last game exists just pass to creating
                if not last_game:
                    # init game number and create a new game instance
                    game_number = g_state.init_number
                else:
                    last_game = last_game[0]
                    game_number = last_game.game_number + 1
                    if last_game.status == "OPEN":
                        async_update_game_instance.delay(
                            game_id=last_game.id, tenant=tenant.schema_name
                        )

                # if break in next few minutes, skip creating new game
                if break_hour == GAME_BREAK_START_H - 1 and break_minute > 60 - (
                    game_constants.KENO_CDM * 2
                ):
                    continue

                # create new game
                result_timestamp = datetime.now() + timedelta(
                    minutes=game_constants.KENO_CDM
                )
                GameInstance.objects.create(
                    shop=g_state.shop,
                    game=game,
                    game_number=game_number,
                    result_timestamp=result_timestamp,
                )


@app.task
def async_update_game_instance(**kwargs):
    update_game_instance(kwargs["game_id"])
