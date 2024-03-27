import json
import os
from decimal import Decimal

from bet.models import BetItem
from config.settings import BASE_DIR

from .base import BaseResultMarker

keno_odds_path = os.path.join(BASE_DIR, "game/keno_odds.json")
with open(keno_odds_path, "r") as file:
    raw = file.read()
    keno_odds = json.loads(raw)


class KenoResultMarker(BaseResultMarker):
    def __init__(self, result: list) -> None:
        super().__init__(result=result)
        heads_c = 0
        tails_c = 0
        self.result.sort()
        for num in self.result:
            if num <= 40:
                heads_c += 1
            else:
                tails_c += 1
        self.heads_tails = {
            "HEADS": heads_c > 10,
            "TAILS": tails_c > 10,
            "EVENS": heads_c == tails_c,
        }

    def count_correct(self, sorted_results: list[int], sorted_picks: list[int]) -> int:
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

    def get_result_Win(self, bet: BetItem) -> Decimal:
        win = 0
        picks = list(map(int, bet.picks.split(",")))
        picks.sort()
        # total guesses
        total = len(picks)
        # count the numbers gussed correctly
        c = self.count_correct(self.result, picks)
        if c > 0:
            # update win
            try:
                odd = keno_odds["Win"][str(total)][str(c)]
                win = odd * float(bet.stake)
            except KeyError:
                pass
        return win

    def get_result_Heads_and_Tails(self, bet: BetItem) -> Decimal:
        win = 0
        if self.heads_tails[bet.picks]:
            win = float(bet.stake) * keno_odds["Heads and Tails"][bet.picks]
        return win
