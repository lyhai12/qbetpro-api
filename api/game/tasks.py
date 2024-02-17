import os
from datetime import datetime, time, timedelta

from config.celery import app
from django_tenants.utils import tenant_context
from game.models import Game, GameInstance
from shop.models import Jackpot, Shop
from tenants.models import Tenant

from . import game_constants
from .utils import (get_jackpot_total, get_max_net, get_shop_bets_qs,
                    get_stakes_wins, get_starting_time, update_game_instance)

GAME_BREAK_START_H = int(os.environ.get("GAME_BREAK_START_H", 19))
GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))


@app.task
def manage_keno(**args):
    # get time and if it's in break hours exit.
    now = datetime.now()
    break_hour = now.hour
    break_minute = now.minute
    # break = utc+3 between 22 - 6
    if break_hour >= GAME_BREAK_START_H and break_hour < GAME_BREAK_END_H:
        return
    tenants = Tenant.objects.exclude(schema_name="public").filter(is_ready=True)
    # for every tenant that's ready
    for tenant in tenants:
        with tenant_context(tenant):
            # if keno game exists
            if not Game.objects.filter(name="keno").exists():
                return
            keno = Game.objects.get(name="keno")
            # get last keno game of today
            today = now.date()
            tomorrow = today + timedelta(1)
            start = datetime.combine(today, time())
            end = datetime.combine(tomorrow, time())
            # for every shop run game instance
            shops = Shop.objects.all()
            for shop in shops:
                last_game = GameInstance.objects.filter(
                    shop=shop,
                    game=keno,
                    created_at__lte=end,
                    created_at__gte=start,
                ).order_by("-created_at")[:1]
                # check if last game exists, upadte the result
                # if no last game exists just pass to creating
                if not last_game:
                    # init game number and create a new game instance
                    game_number = game_constants.KENO_INIT_NUMBER
                else:
                    last_game = last_game[0]
                    game_number = last_game.game_number + 1
                    if last_game.status == "OPEN":
                        async_update_game_instance.delay(
                            game_id=last_game.id, tenant=tenant.schema_name
                        )

                # if break in next few minutes, skip creating new game
                if break_hour == GAME_BREAK_START_H and break_minute > 60 - (
                    game_constants.KENO_CDM * 2
                ):
                    continue

                # create new keno game
                result_timestamp = datetime.now() + timedelta(
                    minutes=game_constants.KENO_CDM
                )
                GameInstance.objects.create(
                    shop=shop,
                    game=keno,
                    game_number=game_number,
                    result_timestamp=result_timestamp,
                )


@app.task
def async_update_game_instance(**args):
    update_game_instance(args["game_id"])


@app.task
def async_seed_system_jackpots(**args):
    """
    system jackpots should consider high odds mostly
    since low odds are already being selected by the sub_select keno func 
    """
    # don't run this func on a break = utc+3 between 22 - 6
    now = datetime.now()
    break_hour = now.hour
    if break_hour >= GAME_BREAK_START_H and break_hour < GAME_BREAK_END_H:
        return
    tenants = Tenant.objects.exclude(schema_name="public").filter(is_ready=True)
    # for every tenant that's ready
    for tenant in tenants:
        with tenant_context(tenant):
            # if the tenant has no keno game exit
            if not Game.objects.filter(name="keno").exists():
                return
            # iterate through shops and seed system jackpots
            shops = Shop.objects.all()
            keno = Game.objects.get(name="keno")
            for shop in shops:
                # get duration
                from_time = get_starting_time(shop.duration)
                # get current running keno game and make that the end for duration
                game = GameInstance.objects.filter(
                    shop=shop,
                    game=keno,
                    status="OPEN"
                ).order_by("-created_at")[:1]
                if not game:
                    to_time = now
                else:
                    to_time = game.created_at                    
                # get net balance = last_stake + user_jackpot - last_win  
                l_stake, l_win = get_stakes_wins(shop, from_time, to_time)
                l_jackpot_total = get_jackpot_total(shop, from_time, to_time, "user")
                max_net = get_max_net(
                        r1=shop.min_retaintion,
                        r2=shop.max_retaintion,
                        temp_r=0.5,
                        l_stake=l_stake,
                        l_win=l_win,
                        l_jackpot_total=l_jackpot_total,
                        c_stake=0,
                    )
                # based on max net create system jackpots, if no system jackpot exists
