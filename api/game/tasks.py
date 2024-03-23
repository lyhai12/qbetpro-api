import os
from datetime import datetime, time, timedelta
from random import randint
from time import sleep

from config.celery import app
from django.utils import timezone
from django_tenants.utils import tenant_context
from game.models import Game, GameInstance
from shop.models import Jackpot, Shop
from tenants.models import Tenant

from . import game_constants
from .utils import (
    get_daily_avg_stake,
    get_freq_stakes,
    get_jackpot_amount,
    get_starting_time,
    max_keno_odds,
    update_game_instance,
)

GAME_BREAK_START_H = int(os.environ.get("GAME_BREAK_START_H", 19))
GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))


@app.task
def update_games(**kwargs):
    """Iterates through games and dispatchs update task"""
    games = game_constants.GAMES
    for i, game_name in enumerate(games):
        update_tenants_game.delay(game_name=game_name)
        # sleep between games to enable the players bet on different games
        sleep_sec = (game_constants.KENO_CDM * 60) / len(games)
        sleep(sleep_sec)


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
            # get last game of today
            today = now.date()
            tomorrow = today + timedelta(1)
            start = datetime.combine(today, time())
            end = datetime.combine(tomorrow, time())
            # for every shop run game instance
            shops = Shop.objects.all()
            for shop in shops:
                last_game = GameInstance.objects.filter(
                    shop=shop,
                    game=game,
                    created_at__lte=end,
                    created_at__gte=start,
                ).order_by("-created_at")[:1]
                # check if last game exists, upadte the result
                # if no last game exists just pass to creating
                if not last_game:
                    # init game number and create a new game instance
                    game_number = game.init_number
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
                    shop=shop,
                    game=game,
                    game_number=game_number,
                    result_timestamp=result_timestamp,
                )


@app.task
def async_update_game_instance(**kwargs):
    update_game_instance(kwargs["game_id"])


@app.task
def seed_system_jackpots(**kwargs):
    """
    system jackpots should consider high odds mostly
    since low odds are already being selected by the sub_select keno func
    """
    tenants = Tenant.objects.exclude(schema_name="public").filter(is_ready=True)
    # for every tenant that's ready
    for tenant in tenants:
        with tenant_context(tenant):
            # if the tenant has no keno game skip
            if not Game.objects.filter(name="keno").exists():
                continue
            # it randomerate through shops and seed system jackpots
            shops = Shop.objects.all()
            for shop in shops:
                create_sys_jackpot.delay(shop_id=shop.id, tenant=tenant.schema_name)


@app.task
def create_sys_jackpot(**kwargs):
    """create system jackpots for a shop"""
    now = timezone.now()
    yesterday = now - timedelta(days=1)
    shop = Shop.objects.get(id=kwargs["shop_id"])
    # check if there are any system jackpots
    # if there are any, ad=nd less than a day old don't create sys jackpots
    active_jackpots = Jackpot.objects.filter(is_active=True, type="system").order_by(
        "-created_at"
    )
    if not active_jackpots:
        # create sys jackpots
        pass
    else:
        # check if last jackpot is greater than a day old, if true remove it, else continue to next shop
        last_jk = active_jackpots[0]
        if last_jk.created_at < yesterday:
            # remove all system jackpots and create sys jackpots
            active_jackpots.delete()
        else:
            # don't create any jackpot
            return
    # get this week sys jackpots
    from_time = get_starting_time("weekly")
    jackpots = Jackpot.objects.filter(
        type="system", accessed_at__gte=from_time, is_active=False
    )
    # avg bet per day, for last week
    avg_stake = get_daily_avg_stake(shop_id=shop.id, days=7)
    avg_stake = float(avg_stake)
    # get selected jackpot, min or max
    # a list of -1 for the five days with no jk, depending n the day it's at
    weekday = now.isoweekday() - 1
    if weekday > 4:
        lottery = []
    else:
        days_rem = 4 - weekday
        lottery = [-1 for i in range(days_rem)]
    # max_jk = 2.5*min_ret, min_jk=min_ret*avg_stake
    max_jk = (avg_stake * (shop.min_retaintion / 100)) * 2.5
    avg_jk = avg_stake * (shop.min_retaintion / 100)
    sm_jk = float(shop.min_stake) * max_keno_odds["2"]
    max_jk_count = 0
    avg_jk_count = 0
    sm_jk_count = 0

    for jk in jackpots:
        if jk.amount <= sm_jk:
            sm_jk_count += 1
        elif jk.amount <= avg_jk:
            avg_jk_count += 1
        else:
            max_jk_count += 1
    if max_jk_count == 0:
        lottery.append(max_jk)
    if avg_jk_count == 0:
        lottery.append(avg_jk)
    if sm_jk_count == 0:
        lottery.append(sm_jk)
    # check if there is any item in lottery, if not return
    if len(lottery) == 0:
        return
    # pick one item from lottery if the value is -1, return
    lottery_pick_idx = randint(0, len(lottery) - 1)
    lottery_pick = lottery[lottery_pick_idx]
    if lottery_pick == -1:
        return
    # get jakpot amount
    # jackpot amount depends on: frequently placed stakes.
    # get last 5 freq stakes = 5stakes
    freq_stakes = get_freq_stakes(shop_id=shop.id)
    amount = get_jackpot_amount(
        max_amount=lottery_pick,
        min_stake=float(shop.min_stake),
        freq_stakes=freq_stakes,
    )
    # choose random number from break_start to break_end-4
    # if jackpot amount less or equals sm_jackpot, make it available instantly
    if amount <= sm_jk:
        act_hour = GAME_BREAK_END_H
    else:
        act_hour = randint(GAME_BREAK_END_H, GAME_BREAK_START_H - 4)
    act_time = now.replace(hour=act_hour, minute=0, second=0, microsecond=0)
    # create sys jackpot
    Jackpot.objects.create(
        shop=shop, type="system", amount=amount, activation_time=act_time
    )
