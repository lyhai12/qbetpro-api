import random

from bet.models import BetItem
from game.models import GameInstance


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
        while sorted_results[ri] <= p:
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
                win = float(bet_item.stake) * float(bet_item.odd)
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
            if c == total:
                # update win
                bet_item.win = float(bet_item.odd) * float(bet_item.stake)
                bet_item.save()
