from bet.models import BetItem

from .base import BaseResultMarker


class KenoResultMarker(BaseResultMarker):
    def __init__(self, result: list, game_rule: dict) -> None:
        super().__init__(result=result, game_rule=game_rule)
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

    def get_result_Win(self, bet: BetItem) -> float:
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
                odd = self.game_rule["Win"][str(total)][str(c)]
                win = odd * float(bet.stake)
            except KeyError:
                pass
        return win

    def get_result_Heads_and_Tails(self, bet: BetItem) -> float:
        win = 0
        if self.heads_tails[bet.picks]:
            win = float(bet.stake) * self.game_rule["Heads and Tails"][bet.picks]
        return win
