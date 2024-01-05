import json
import os
import random
from collections import defaultdict
from itertools import combinations

from config.settings import BASE_DIR

from .bet_item import BetItem

keno_odds_path = os.path.join(BASE_DIR, "game/keno_odds.json")
with open(keno_odds_path, "r") as file:
    raw = file.read()
    keno_odds = json.loads(raw)


class Keno:
    """
    Class Keno: Keno game
    """

    def __init__(self, id: int, number: int, result: list[int]):
        self.id = id
        self.number = number
        self.result = result
        self.hte_result = {"HEADS": 0, "TAILS": 0, "EVENS": 0}
        self.result.sort()
        self.calc_hte_result()

    @staticmethod
    def create_keno_result() -> list:
        nums = [item for item in range(1, 81)]
        picks = []
        for i in range(20):
            rand_pick = random.randint(0, len(nums) - 1)
            picks.append(nums.pop(rand_pick))
        return picks

    @staticmethod
    def parse_result(result):
        return list(map(int, result.split(",")))

    def calc_hte_result(self):
        heads_c = 0
        tails_c = 0
        for num in self.result:
            if num <= 40:
                heads_c += 1
            else:
                tails_c += 1
        if heads_c > 10:
            self.hte_result["HEADES"] = keno_odds["Heads and Tails"]["HEADS"]
        elif tails_c > 10:
            self.hte_result["TAILS"] = keno_odds["Heads and Tails"]["TAILS"]
        else:
            self.hte_result["EVENS"] = keno_odds["Heads and Tails"]["EVENS"]

    def calc_win(self, bet: BetItem) -> float:
        # handle based on market type
        if bet.market == "Heads and Tails":
            return self.hte_result[bet.picks] * int(bet.stake)
        else:
            picks = list(map(int, bet.picks.split(",")))
            picks.sort()
            # total gusses
            total = len(picks)
            # count the numbers guessed correctly
            c = count_correct(self.result, picks)
            if c > 0:
                try:
                    odd = keno_odds["Win"][str(total)][str(c)]
                except KeyError:
                    odd = 0
                win = odd * int(bet.stake)
                return win
            return 0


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


def calc_max_win(bet: BetItem, wins: dict, sub_wins: dict):
    if bet.market == "Heads and Tails":
        win = keno_odds["Heads and Tails"][bet.picks] * int(bet.stake)
        id = bet.picks
        wins[id] += win
    else:
        picks = list(bet.picks.split(","))
        picks.sort()
        # total gusses
        total_len = len(picks)
        total_id = ",".join(picks)
        # odds related to total guesses
        odds = keno_odds["Win"][str(total_len)]
        for r, odd in odds.items():
            combs = combinations(picks, int(r))
            # for each combination calculate win
            for c in combs:
                win = odd * int(bet.stake)
                id = ",".join(c)
                wins[id] += win
                # add to sub wins
        for sub_r, sub_odd in odds.items():
            if sub_r == str(total_len):
                continue
            sub_combs = combinations(picks, int(sub_r))
            for sub_c in sub_combs:
                sub_win = sub_odd * int(bet.stake)
                sub_id = ",".join(sub_c)

                sub_wins[f"{total_id}|{sub_id}"] += sub_win


def max_win_and_selections_count_without_ht(bet_items: list[BetItem]) -> dict:
    # not considering heads and tails selections
    bets_max_win = defaultdict(list)
    selections_count = defaultdict(int)
    for bet in bet_items:
        # if not number selction remove it from result
        if bet.market != "Win":
            continue
        # update count
        # calculate max win and append it to the dictionary
        selections = bet.picks.split(",")
        total_len = len(selections)
        for selection in selections:
            selections_count[selection] += 1
        odd = keno_odds["Win"][str(total_len)][str(total_len)]
        max_win = float(bet.stake) * odd
        max_win = str(int(max_win))
        bets_max_win[max_win].append(bet)

    return bets_max_win, selections_count
