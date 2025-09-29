from datetime import datetime, timedelta
from random import randint, shuffle
from typing import Type, Union

from bet.models import BetItem
from django.db.models import Count, F, Q, QuerySet, Sum
from django.utils import timezone
from game.algorithms.game_mode import GameMode
from game.algorithms.utils import get_retaintion, get_temperature_by_stake
from game.models import Game, GameInstance, GameState
from game.result_generators import (
    BaseResultGenerator,
    KenoResultGenerator,
    SpinResultGenerator,
)
from game.result_markers import BaseResultMarker, KenoResultMarker, SpinResultMarker
from shop.models import Jackpot, Shop

result_generators: dict[str, Type[BaseResultGenerator]] = {
    "spin": SpinResultGenerator,
    "keno": KenoResultGenerator,
    "redkeno": KenoResultGenerator,
}
result_markers: dict[str, Type[BaseResultMarker]] = {
    "spin": SpinResultMarker,
    "keno": KenoResultMarker,
    "redkeno": KenoResultMarker,
}


def get_market_odd(market: str, picks: str, game_name: str, game_rule: dict) -> float:
    if game_name == "keno" or game_name == "redkeno":
        if market == "Win":
            selections_count = len(picks.split(","))
            odd = game_rule["Win"][str(selections_count)][str(selections_count)]
        elif market == "Heads and Tails":
            odd = game_rule["Heads and Tails"][picks]
        return odd
    elif game_name == "spin":
        odd = game_rule[market]
        return odd
    # if game_name is unknown return 0.0
    return 0.0


def create_keno_result() -> list:
    nums = [item for item in range(1, 81)]
    picks = []
    for _ in range(20):
        rand_pick = randint(0, len(nums) - 1)
        picks.append(nums.pop(rand_pick))
    return picks


def parse_result(res: str) -> list:
    res = res.strip()
    if res == "":
        return []
    return [{"value": int(item), "label": item} for item in res.split(",")]


def get_starting_time(choice: str) -> datetime:
    now = datetime.now()
    if choice == "hourly":
        now = now.replace(minute=0, second=0, microsecond=0)
        return now
    elif choice == "daily":
        now = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return now
    elif choice == "weekly":
        now = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=datetime.today().isoweekday() % 7
        )
        return now
    else:
        now = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=now.day - 1
        )
        return now


def get_freq_stakes(shop_id: int):
    qs = (
        BetItem.objects.filter(bet__shop__id=shop_id)
        .values(stake_group=F("stake"))
        .annotate(count=Count("pk"))
        .order_by("-count")[:5]
    )
    freq_stakes = [float(bet["stake_group"]) for bet in qs]
    return freq_stakes


def get_daily_avg_stake(shop_id, days):
    today = datetime.now().date()
    last_days = [today - timedelta(i + 1) for i in range(days)]

    qs = BetItem.objects.filter(created_at__date__gte=today - timedelta(days=days))

    if shop_id is not None:
        qs = qs.filter(bet__shop__id=shop_id)

    stake_qs = (
        qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .values(datedate=F("created_at__date"))
        .annotate(sum=Sum("stake"))
    )

    stake_data = {r["datedate"]: r["sum"] for r in stake_qs}

    stake_total = 0
    days_total = 0
    for _, date in enumerate(last_days):
        stake = stake_data.get(date, 0)
        if stake > 0:
            stake_total += stake
            days_total += 1
    if days_total == 0:
        # return default avg bet = 1000
        return 1000
    avg = stake_total / days_total
    return int(avg)


def get_stakes_wins(
    shop: Shop, game: Game, from_time: datetime, to_time: datetime
) -> tuple[float, float]:
    l_shop_bets = get_shop_bets_qs(shop, game, from_time, to_time)
    l_stake = l_shop_bets.aggregate(Sum("stake"))["stake__sum"]
    l_stake = float(l_stake) if l_stake is not None else 0
    l_win = l_shop_bets.aggregate(Sum("win"))["win__sum"]
    l_win = float(l_win) if l_win is not None else 0
    return l_stake, l_win


def get_accessed_jackpot_total(
    shop: Shop, from_time: datetime, to_time: datetime, jackpot_type: str
):
    # last user specified jackpots should not be considered for max net calc
    l_jackpot_total = Jackpot.objects.filter(
        shop=shop,
        is_active=False,
        accessed_at__gte=from_time,
        accessed_at__lte=to_time,
        type=jackpot_type,
    ).aggregate(Sum("amount"))["amount__sum"]
    l_jackpot_total = float(l_jackpot_total) if l_jackpot_total is not None else 0
    return l_jackpot_total


def get_shop_bets_qs(shop: Shop, game: Game, from_time: datetime, to_time: datetime):
    qs = BetItem.objects.filter(
        bet__shop=shop,
        game__game=game,
        created_at__gte=from_time,
        created_at__lte=to_time,
    ).filter(~Q(bet__status="CANCELLED"))
    return qs


def get_game_max_win(
    r1: int,
    r2: int,
    temp_r: float,
    temperature: float,
    l_stake: float,
    l_win: float,
    l_jackpot_total: float,
    c_stake: float,
    g_state: GameState,
    avg_stake: float,
) -> float:
    game_mode = GameMode()
    max_win_fn = getattr(game_mode, f"{g_state.mode}")
    win = max_win_fn(
        r1=r1,
        r2=r2,
        temp_r=temp_r,
        temperature=temperature,
        l_stake=l_stake,
        l_win=l_win,
        l_jackpot_total=l_jackpot_total,
        c_stake=c_stake,
        g_state=g_state,
        avg_stake=avg_stake,
    )
    return win


def get_game_result(
    game_instance: GameInstance,
    bets: QuerySet[BetItem],
    ResultGenerator: Type[BaseResultGenerator],
) -> Union[int | list]:
    now = timezone.now()
    shop = game_instance.shop
    # return a simple random result if there are no bets
    if len(bets) == 0:
        # return a random result
        result = ResultGenerator.get_random_result()
        return result

    # starting time based on retaintion duration config [hourly, daily, weekly, monthly]
    from_time = get_starting_time(shop.duration)
    from_last_7_days = from_time - timedelta(days=7)
    to_time = game_instance.created_at
    # get last shop bets that are not cancelled
    l_shop_bets = get_shop_bets_qs(shop, game_instance.game, from_last_7_days, to_time)
    l_stake, l_win = get_stakes_wins(shop, game_instance.game, from_time, to_time)
    l_jackpot_total = get_accessed_jackpot_total(shop, from_time, to_time, "user")
    c_stake = bets.aggregate(Sum("stake"))["stake__sum"]
    c_stake = float(c_stake) if c_stake is not None else 0
    # get average bet count
    max_stake = 0.0
    min_stake = 0.0
    avg_stake = 0.0
    stake_sum = 0
    game_stakes = l_shop_bets.values("game__id").annotate(stake=Sum("stake"))
    # initialize min stake
    if len(game_stakes) > 0:
        min_stake = game_stakes[0]["stake"]
    for game_stake in game_stakes:
        stake = game_stake["stake"]
        stake_sum += stake
        if stake > max_stake:
            max_stake = stake
        if stake < min_stake:
            min_stake = stake
    if len(game_stakes) != 0:
        avg_stake = stake_sum / len(game_stakes)
    avg_stake = float(avg_stake)
    max_stake = float(max_stake)
    min_stake = float(min_stake)
    t_stake = get_temperature_by_stake(
        avg_stake=avg_stake,
        max_stake=max_stake,
        min_stake=min_stake,
        c_stake=c_stake,
    )
    temperature = t_stake
    temp_r = get_retaintion(
        r1=shop.min_retaintion, r2=shop.max_retaintion, temperature=temperature
    )

    # get game state
    g_states = GameState.objects.filter(
        shop=shop, game=game_instance.game
    ).select_related("game_rule")[:1]
    g_state = g_states[0]
    # get game rule
    game_rule = g_state.game_rule.rule

    max_win = get_game_max_win(
        r1=shop.min_retaintion,
        r2=shop.max_retaintion,
        temp_r=temp_r,
        temperature=temperature,
        l_stake=l_stake,
        l_win=l_win,
        l_jackpot_total=l_jackpot_total,
        c_stake=c_stake,
        g_state=g_state,
        avg_stake=avg_stake,
    )
    # select from active jackpots
    # TODO: make jackpots available for all games
    if game_instance.game.name == "keno" or game_instance.game.name == "redkeno":
        jackpots = Jackpot.objects.filter(
            shop=game_instance.shop, is_active=True, activation_time__lte=now
        )
    else:
        jackpots = []
    shuffled_bets = list(bets)
    shuffle(shuffled_bets)
    result_generator = ResultGenerator(
        bets=shuffled_bets, max_net=max_win, jackpots=jackpots, game_rule=game_rule
    )
    if result_generator.result is None:
        raise Exception("Result could not be generated.")
    result = result_generator.result
    if (
        result_generator.jackpot_data is not None
        and result_generator.jackpot_data["is_selected"]  # noqa
    ):
        jackpot = result_generator.jackpot_data["jackpot"]
        game_instance.jackpot = jackpot
        jackpot.is_active = False
        jackpot.accessed_at = now
        jackpot.save()
    # save game state
    g_state.save()

    return result


def update_bets(
    bets: list[BetItem],
    result: Union[int | list],
    game_rule: dict,
    ResultMarker: Type[BaseResultMarker],
) -> None:
    # for each bet item update the win
    result_marker = ResultMarker(result, game_rule)
    for bet in bets:
        market = bet.market
        if market == "Heads and Tails":
            market = "Heads_and_Tails"
        get_result_fn = getattr(result_marker, f"get_result_{market}")
        win = get_result_fn(bet)
        if win > 0:
            bet.win = win
            bet.save()


def update_game_instance(game_id: int) -> None:
    game_instance = GameInstance.objects.get(pk=game_id)
    bets = BetItem.objects.filter(game=game_instance)
    ResultGenerator: Type[BaseResultGenerator] = result_generators[
        game_instance.game.name
    ]
    # get result
    result = get_game_result(
        game_instance=game_instance,
        bets=bets,
        ResultGenerator=ResultGenerator,
    )
    # update result and result timestamp
    now = datetime.now()
    game_instance.result = ResultGenerator.parse_result(result)
    game_instance.result_timestamp = now
    game_instance.status = "CLOSED"
    game_instance.save()
    # update bets
    game_rule = {}
    # get game rule if there are bets
    if len(bets) > 0:
        game_states = GameState.objects.filter(
            shop=game_instance.shop, game=game_instance.game
        ).select_related("game_rule")[:1]
        game_rule = game_states[0].game_rule.rule
    update_bets(
        bets=bets,
        result=result,
        game_rule=game_rule,
        ResultMarker=result_markers[game_instance.game.name],
    )
