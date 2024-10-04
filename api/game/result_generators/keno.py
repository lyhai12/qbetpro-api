import math
import random

from bet.models import BetItem
from shop.models import Jackpot

from .base import BaseResultGenerator
from .keno_helper import Keno, KenoAlg1


def calc_game_turnover(game: Keno, bets: list[BetItem]):
    stake = 0
    win = 0.0
    for bet in bets:
        stake += int(bet.stake)
        win += game.calc_win(bet)
    if stake == 0:
        r = 100.0
    else:
        r = (stake - win) / stake
        r = math.floor(r * 100)
    return {"stake": stake, "win": win, "retaintion": r}


class KenoResultGenerator(BaseResultGenerator):
    def __init__(
        self,
        bets: list[BetItem],
        max_net: float,
        jackpots: list[Jackpot],
        game_rule: dict,
    ) -> None:
        self.nums = [str(n) for n in range(1, 81)]
        self.unselected: list[str] = []
        super().__init__(
            bets=bets, max_net=max_net, jackpots=jackpots, game_rule=game_rule
        )

    def select_unique(self):
        """
        Select unique numbers which are lower than max_net
        """
        alg = KenoAlg1(game_rule=self.game_rule)
        numbers_freq = alg.get_numbers_freq(bets=self.bets)
        temp_s, jackpot_data = alg.get_game_selections(
            bets=self.bets,
            numbers_freq=numbers_freq,
            max_net=self.max_net,
            jackpots=self.jackpots,
        )
        # set jackpot data
        self.jackpot_data = jackpot_data
        if jackpot_data["is_selected"]:
            if jackpot_data["selections"] is not None:
                self.jackpot_selections = set(
                    map(int, jackpot_data["selections"].split(","))
                )
            self.jackpot_amount = jackpot_data["amount"]
            self.max_net_with_jackpot = self.max_net + jackpot_data["amount"]

        if len(temp_s) > 20:
            temp_s = list(temp_s)
            diff = len(temp_s) - 20
            for _ in range(diff):
                temp_s.pop()
        else:
            diff = 20 - len(temp_s)
            for _ in range(diff):
                if len(self.unselected) == 0:
                    break
                temp_s.add(
                    self.unselected.pop(random.randint(0, len(self.unselected) - 1))
                )

        self.remove_selected(temp_s)

        diff = 20 - len(temp_s)

        if diff > 0:
            new_selections = self.get_random(diff)
            for s in new_selections:
                temp_s.add(s)

        return temp_s

    def remove_selected(self, selected: list[str]) -> None:
        for s in selected:
            self.nums.remove(s)

    def get_random(self, count) -> list[str]:
        rand_selection = []
        for _ in range(count):
            index = random.randint(0, len(self.nums) - 1)
            s = self.nums.pop(index)
            rand_selection.append(s)
        return rand_selection

    def get_random_sparse_nums(self) -> list:
        selection = set()
        base = 0
        while base < 80:
            low = base + 1
            high = base + 4
            base = high
            s = random.randint(low, high)
            selection.add(s)
        return list(selection)

    def get_best_selection(self, selections: dict) -> list[int]:
        # prefer "s1" if difference is less than 0.25
        selections_ls: dict[str, list[int]] = {}
        for k, v in selections.items():
            selections_ls[k] = list(v)
        selection = selections_ls["s1"]
        game = Keno(game_id=0, number=0, result=selection, game_rule=self.game_rule)
        net = calc_game_turnover(game, self.bets)
        raw_min = self.max_net_with_jackpot - net["win"]
        if raw_min >= 0:
            return selection
        # if there is a negative return, consider the other bet selections
        for k, v in selections_ls.items():
            if k == "s1":
                continue
            game = Keno(game_id=0, number=0, result=v, game_rule=self.game_rule)
            net = calc_game_turnover(game, self.bets)
            new_raw_min = self.max_net_with_jackpot - net["win"]
            # get the one closer to 0
            if new_raw_min == 0:
                return v
            # if new_raw_min > 0:
            #     # new raw_min is positive
            #     if raw_min > 0 and new_raw_min < raw_min:
            #         raw_min = new_raw_min
            #         selection = v
            #     elif raw_min < 0 and (new_raw_min * 0.5) < abs(raw_min):
            #         raw_min = new_raw_min
            #         selection = v
            # else:
            #     # new raw_min is negative
            #     if raw_min < 0 and abs(new_raw_min) < abs(raw_min):
            #         raw_min = new_raw_min
            #         selection = v
            #     elif raw_min > 0 and abs(new_raw_min) < (abs(raw_min) * 0.5):
            #         raw_min = new_raw_min
            #         selection = v
            if raw_min < 0 and new_raw_min > raw_min:
                raw_min = new_raw_min
                selection = v
            elif raw_min > 0 and new_raw_min > 0 and new_raw_min < raw_min:
                raw_min = new_raw_min
                selection = v
        if raw_min < 0:
            i = 0
            while i < 10:
                i += 1
                if i == 1:
                    v = self.get_random_sparse_nums()
                else:
                    v = self.get_random_result()
                game = Keno(game_id=0, number=0, result=v, game_rule=self.game_rule)
                net = calc_game_turnover(game, self.bets)
                new_raw_min = self.max_net_with_jackpot - net["win"]
                if new_raw_min >= 0:
                    raw_min = new_raw_min
                    selection = v
                    break
                elif raw_min < 0 and new_raw_min > raw_min:
                    raw_min = new_raw_min
                    selection = v
        return selection

    def selections_with_jackpot(self, selections: dict, jackpot_data: dict):
        # iterate through selections and make sure the jackpot selections are present
        no_jk_bet_selections = list(map(int, jackpot_data["bet_item"].picks.split(",")))
        # get selections that are not in jackpot
        for jk in self.jackpot_selections:
            no_jk_bet_selections.remove(jk)

        for key, _ in selections.items():
            for jk in self.jackpot_selections:
                selections[key].add(jk)
            overflow = len(selections[key]) - 20
            # remove overflow selections that are from jackpot bet item
            if overflow > 0:
                selection_list = list(selections[key])
                j = 0
                for _ in range(overflow):
                    for z in range(j, len(selection_list)):
                        j += 1
                        item = selection_list[z]
                        if item in no_jk_bet_selections:
                            selections[key].remove(item)
                            break
            # re-compute overflow, and remove remaining overflow selections
            overflow = len(selections[key]) - 20
            if overflow > 0:
                selection_list = list(selections[key])
                j = 0
                for _ in range(overflow):
                    for z in range(j, len(selection_list)):
                        j += 1
                        item = selection_list[z]
                        if item not in self.jackpot_selections:
                            selections[key].remove(item)
                            break
        return selections

    def clean_selection(self, s: list[int]) -> list[int]:
        random.shuffle(s)
        # jackpot last number at last
        if len(self.jackpot_selections) > 0:
            jk1 = list(self.jackpot_selections)[0]
            s.remove(jk1)
            s.append(jk1)
        return s

    def gen_result(self) -> list[int]:
        """generates a result, should be accessed by the parent class only

        Returns:
            list[int]: 20 unique picks for the result
        """
        # generate 4 selections and choose the one that is close to net outcome
        s1 = list(map(int, self.select_unique()))
        selections = {
            "s1": set(s1),
            "s2": set(map(int, self.get_random(20))),
            "s3": set(map(int, self.get_random(20))),
            "s4": set(map(int, self.nums)),
        }
        # add the jackpot numbers to the selections
        if self.jackpot_data is not None and self.jackpot_data["is_selected"]:
            selections = self.selections_with_jackpot(selections, self.jackpot_data)
        best_selection = self.get_best_selection(selections)
        best_selection = list(best_selection)
        # better patterned result
        s = self.clean_selection(best_selection)
        return s

    @staticmethod
    def get_random_result() -> list[int]:
        result = Keno.create_keno_result()
        return result

    @staticmethod
    def parse_result(result) -> str:
        result = ",".join(map(str, result))
        return result
