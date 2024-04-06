from random import randint

from bet.models import BetItem
from game.result_markers.spin import SpinResultMarker
from shop.models import Jackpot

from .base import BaseResultGenerator


class SpinResultGenerator(BaseResultGenerator):
    def __init__(
        self,
        bets: list[BetItem],
        max_net: float,
        jackpots: list[Jackpot],
        game_rule: dict,
    ) -> None:
        super().__init__(
            bets=bets, max_net=max_net, jackpots=jackpots, game_rule=game_rule
        )

    def get_total_win(self, result: int) -> float:
        sum = 0
        result_marker = SpinResultMarker(result=result, game_rule=self.game_rule)
        for bet in self.bets:
            fn = getattr(result_marker, f"get_result_{bet.market}")
            sum += fn(bet)
        return sum

    def gen_result(self) -> int:
        results_win = []
        # calculate total win for each result 0-36
        # rank them based on distance from max_net
        for i in range(0, 37):
            wins_sum = self.get_total_win(i)
            diff = self.max_net - wins_sum
            pos_diff = abs(diff)
            results_win.append({"result": i, "rank": pos_diff})

        # sort to get closest to max_net results
        results_win.sort(key=lambda x: x["rank"])

        # generate candidates and randomly select one of closest vals
        candidates = []
        init_candidate = results_win[0]
        candidates.append(init_candidate)
        for item in results_win:
            if item["result"] == init_candidate["result"]:
                continue
            max_diff = init_candidate["rank"] + 0.2 * init_candidate["rank"]
            if not item["rank"] <= max_diff:
                break
            candidates.append(item)
        result = int(candidates[0]["result"])
        if len(candidates) > 1:
            selected_idx = randint(0, len(candidates) - 1)
            result = int(candidates[selected_idx]["result"])
        return result

    @staticmethod
    def get_random_result() -> int:
        result = randint(0, 36)
        return result

    @staticmethod
    def parse_result(result) -> str:
        return str(result)
