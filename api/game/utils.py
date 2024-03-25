import json
import os
import random
from datetime import datetime, timedelta

from bet.models import BetItem
from config.settings import BASE_DIR
from django.db.models import Count, F, Q, Sum
from django.utils import timezone
from game.algorithms.keno import Keno
from game.algorithms.retaintion import GenerateResult
from game.algorithms.utils import get_max_net, get_retaintion, get_temperature
from game.models import Game, GameInstance, GameState
from game.result import SpinResult
from shop.models import Jackpot, Shop

keno_odds_path = os.path.join(BASE_DIR, "game/keno_odds.json")
with open(keno_odds_path, "r") as file:
    raw = file.read()
    keno_odds = json.loads(raw)

spin_odds_path = os.path.join(BASE_DIR, "game/spin_odds.json")
with open(spin_odds_path, "r") as file:
    raw = file.read()
    spin_odds = json.loads(raw)

max_keno_odds = {}
for key, odds in keno_odds["Win"].items():
    max_keno_odds[key] = max([odd for _, odd in odds.items()])


def get_market_odd(market: str, picks: str, game_name: str) -> float:
    if game_name == "keno":
        if market == "Win":
            c = len(picks.split(","))
            odd = max_keno_odds[str(c)]
        elif market == "Heads and Tails":
            odd = keno_odds["Heads and Tails"][picks]
        return odd
    elif game_name == "spin":
        odd = spin_odds[market]
        return odd


def create_keno_result() -> list:
    nums = [item for item in range(1, 81)]
    picks = []
    for i in range(20):
        rand_pick = random.randint(0, len(nums) - 1)
        picks.append(nums.pop(rand_pick))
    return picks


def parse_result(res: str) -> list:
    res = res.strip()
    if res == "":
        return []
    return [{"value": int(item), "label": item} for item in res.split(",")]


def count_correct(sorted_results: list[int], sorted_picks: list[int]) -> int:
    ri = 0
    c = 0
    for p in sorted_picks:
        if ri > len(sorted_results) - 1:
            break
        while ri < len(sorted_results) and sorted_results[ri] <= p:
            if p == sorted_results[ri]:
                c += 1
                ri += 1
                break
            ri += 1
    return c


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


def get_jackpot_amount(max_amount: float, min_stake: float, freq_stakes: list) -> float:
    odds = [v[k] for k, v in keno_odds["Win"].items()]
    # pick only first 4 selections
    odds = odds[:4]
    rev_odds = reversed(odds)
    for odd in rev_odds:
        for s in freq_stakes:
            amount = s * odd
            if amount <= max_amount:
                return amount

    fallback = min_stake * odds[0]
    return fallback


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
    for i, date in enumerate(last_days):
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
) -> dict:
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


def get_keno_result(game_instance: GameInstance) -> list[int]:
    now = timezone.now()
    # current game bets
    bets = BetItem.objects.filter(game=game_instance).order_by("?")
    shop = game_instance.shop
    if len(bets) == 0:
        # return a random result
        result = Keno.create_keno_result()
        return result

    # get starting time based on retaintion duration config [hourly, daily, weekly, monthly]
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
    max_bets_count = 0
    avg_bets_count = 0
    c_sum = 0
    bets_count = l_shop_bets.values("game__id").annotate(count=Count("game__id"))
    if len(bets_count) > 0:
        for bet_count in bets_count:
            count = bet_count["count"]
            c_sum += count
            if count > max_bets_count:
                max_bets_count = count
        avg_bets_count = c_sum / len(bets_count)
    temperature = get_temperature(
        avg_bets_count=avg_bets_count,
        max_bets_count=max_bets_count,
        c_bets_count=bets.count(),
    )
    temp_r = get_retaintion(
        r1=shop.min_retaintion, r2=shop.max_retaintion, temperature=temperature
    )

    # get game state
    g_states = GameState.objects.filter(shop=shop, game=game_instance.game)[:1]
    g_state = g_states[0]

    if temperature >= 0.65:
        g_state.streak_count += 1

    wait_index = g_state.wait_index
    streak_activated = g_state.streak_count >= g_state.streak_activation_point
    streak_amount = 0

    if streak_activated:
        streak_amount = float(g_state.streak_amount)
        g_state.streak_count = 0
        g_state.streak_amount = 0

    max_net, new_wait_index = get_max_net(
        r1=shop.min_retaintion,
        r2=shop.max_retaintion,
        temp_r=temp_r,
        temperature=temperature,
        l_stake=l_stake,
        l_win=l_win,
        l_jackpot_total=l_jackpot_total,
        c_stake=c_stake,
        wait_index=wait_index,
        streak_amount=streak_amount,
    )
    # select from active jackpots
    jackpots = Jackpot.objects.filter(
        shop=game_instance.shop, is_active=True, activation_time__lte=now
    )
    gen = GenerateResult(
        max_net=max_net,
        bets=bets,
        jackpots=jackpots,
    )
    result = gen.selection
    if gen.jackpot_data is not None and gen.jackpot_data["is_selected"]:
        jackpot = gen.jackpot_data["jackpot"]
        game_instance.jackpot = jackpot
        jackpot.is_active = False
        jackpot.accessed_at = now
        jackpot.save()

    g_state.wait_index = new_wait_index
    g_state.streak_amount += int(c_stake * 0.05)
    g_state.save()

    return result


def update_keno_bets(bets: list[BetItem], result: list[int]) -> None:
    heads_c = 0
    tails_c = 0
    # sort to calculate evens odd market
    result.sort()
    for num in result:
        if num <= 40:
            heads_c += 1
        else:
            tails_c += 1
    heads_tails = {
        "HEADS": heads_c > 10,
        "TAILS": tails_c > 10,
        "EVENS": heads_c == tails_c,
    }
    # for each bet item update the win
    for bet_item in bets:
        if bet_item.market == "Heads and Tails":
            if heads_tails[bet_item.picks]:
                win = (
                    float(bet_item.stake) * keno_odds["Heads and Tails"][bet_item.picks]
                )
                if win > 0:
                    bet_item.win = win
                    bet_item.save()
                continue
        if bet_item.market == "Win":
            picks = list(map(int, bet_item.picks.split(",")))
            picks.sort()
            # total gusses
            total = len(picks)
            # count the numbers gussed correctly
            c = count_correct(result, picks)
            if c > 0:
                # update win
                try:
                    odd = keno_odds["Win"][str(total)][str(c)]
                    win = odd * float(bet_item.stake)
                    if win > 0:
                        bet_item.win = win
                        bet_item.save()
                except KeyError:
                    pass


def update_spin_bets(bets: list[BetItem], result: int) -> None:
    # for each bet item update the win
    spin_result = SpinResult()
    for bet_item in bets:
        get_result_fn = getattr(spin_result, f"get_result_{bet_item.market}")
        win = get_result_fn(bet_item, result)
        if win > 0:
            bet_item.win = win
            bet_item.save()


def update_keno_game(game_instance: GameInstance) -> None:
    bets = BetItem.objects.filter(game=game_instance)
    # get result
    result = get_keno_result(game_instance)
    # update result and result timestamp
    now = datetime.now()
    game_instance.result = ",".join(map(str, result))
    game_instance.result_timestamp = now
    game_instance.status = "CLOSED"
    game_instance.save()
    # update bets
    update_keno_bets(bets=bets, result=result)


def update_spin_game(game_instance: GameInstance) -> None:
    bets = BetItem.objects.filter(game=game_instance)
    # get result
    result = random.randint(0, 36)
    # update result and result timestamp
    now = datetime.now()
    game_instance.result = str(result)
    game_instance.result_timestamp = now
    game_instance.status = "CLOSED"
    game_instance.save()
    # update bets
    update_spin_bets(bets=bets, result=result)


def update_game_instance(id: int) -> None:
    game_instance = GameInstance.objects.get(pk=id)
    if game_instance.game.name == "keno":
        update_keno_game(game_instance)
    elif game_instance.game.name == "spin":
        update_spin_game(game_instance)
