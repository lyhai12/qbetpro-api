import random

from shop.models import Jackpot

from .bet_item import BetItem
from .keno import Keno, get_game_selections, get_numbers_freq
from .utils import calc_game_turnover


class GenerateResult:
    def __init__(
        self,
        max_net: int,
        bets: list[BetItem],
        jackpots: list[Jackpot],
    ) -> None:
        self.selection: list[int] = []
        self.max_net = max_net
        self.bets = bets
        self.jackpots = jackpots
        self.jackpot_selections = set()
        self.jackpot_amount = 0
        self.max_net_with_jackpot = max_net + self.jackpot_amount
        self.jackpot_data = None
        self.nums = [str(n) for n in range(1, 81)]
        self.unselected = []
        self.gen_result()

    def select_unique(self):
        """
        Select unique numbers which are lower than max_net
        """
        numbers_freq = get_numbers_freq(bets=self.bets)
        temp_s, jackpot_data = get_game_selections(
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
            for i in range(diff):
                temp_s.pop()
        else:
            diff = 20 - len(temp_s)
            for i in range(diff):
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
        for i in range(count):
            index = random.randint(0, len(self.nums) - 1)
            s = self.nums.pop(index)
            rand_selection.append(s)
        return rand_selection

    def get_best_selection(self, selections: dict) -> str:
        # prefer s1 if difference is less than 0.25
        selections_ls = {}
        for k, v in selections.items():
            selections_ls[k] = list(v)
        selection = selections_ls["s1"]
        selection_key = "s1"
        game = Keno("0", "0", selection)
        net = calc_game_turnover(game, self.bets)
        raw_min = self.max_net_with_jackpot - net["win"]
        s_min = abs(raw_min)
        if raw_min >= 0:
            return selection
        # if there is a negative return, consider the other bet selections
        for k, v in selections_ls.items():
            if k == "s1":
                continue
            game = Keno("0", "0", v)
            net = calc_game_turnover(game, self.bets)
            new_min = abs(self.max_net_with_jackpot - net["win"])
            # compare it with new_min + 0.25 of new_min, to support s1 better
            if selection_key == "s1":
                if new_min < s_min:
                    s_min = new_min
                    selection = v
                    selection_key = k
            else:
                if new_min < s_min:
                    s_min = new_min
                    selection = v
                    selection_key = k

        return selection

    def selections_with_jackpot(self, selections: dict, jackpot_data: dict):
        # iterate through selections and make sure the jackpot selections are present
        no_jk_bet_selections = list(map(int, jackpot_data["bet_item"].picks.split(",")))
        # get selections that are not in jackpot
        for jk in self.jackpot_selections:
            no_jk_bet_selections.remove(jk)

        for key, selection in selections.items():
            for jk in self.jackpot_selections:
                selections[key].add(jk)
            overflow = len(selections[key]) - 20
            # remove overflow selections that are from jackpot bet item
            if overflow > 0:
                selection_list = list(selections[key])
                j = 0
                for i in range(overflow):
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
                for i in range(overflow):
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

    def gen_result(self):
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
        self.selection = s
