import json
import os
import random

from bet.models import BetItem
from config.settings import BASE_DIR
from game.models import GameInstance

from . import game_constants

keno_odds_path = os.path.join(BASE_DIR, "common/keno_odds.json")
with open(keno_odds_path, "r") as file:
    raw = file.read()
    keno_odds = json.loads(raw)

max_keno_odds = {}
for key, odds in keno_odds["Win"].items():
    max_keno_odds[key] = max([odd for _, odd in odds.items()])


def get_market_odd(market: str, picks: str) -> float:
    if market == "Win":
        c = len(picks.split(","))
        odd = max_keno_odds[str(c)]
    elif market == "Heads and Tails":
        odd = keno_odds["Heads and Tails"][picks]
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


def update_bets(id: int) -> None:
    game = GameInstance.objects.get(pk=id)
    result = list(map(int, game.result.split(",")))
    heads_c = 0
    tails_c = 0
    # sort, calculate evens odd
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

    # get bet items for that game instance
    bet_items = BetItem.objects.filter(game=game)
    # for each bet item update the win
    for bet_item in bet_items:
        if bet_item.market == "Heads and Tails":
            if heads_tails[bet_item.picks]:
                win = (
                    float(bet_item.stake) * keno_odds["Heads and Tails"][bet_item.picks]
                )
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
                    bet_item.win = odd * float(bet_item.stake)
                    bet_item.save()
                except KeyError:
                    pass
