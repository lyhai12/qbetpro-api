import random
from collections import defaultdict
from itertools import combinations

from .bet_item import BetItem
from .keno import Keno, calc_max_win, get_game_selections, get_numbers_freq
from .utils import calc_game_turnover


class SelectionsWin:
    def __init__(self, bets: list[BetItem]):
        self.bets = bets
        self.s_wins = defaultdict(int)
        self.sub_wins = defaultdict(int)
        self.ht_wins = defaultdict(int)
        self.unselected = [str(item) for item in range(1, 81)]
        self.get_bets_selections_win()

    def calc_win_selections_win(self, bet: BetItem):
        picks = bet.picks.split(",")
        # remove picks from unselected
        for p in picks:
            try:
                self.unselected.remove(p)
            except ValueError:
                pass
        # get every possible combination of picks
        calc_max_win(bet, self.s_wins, self.sub_wins)

    def calc_ht_selections_win(self, bet: BetItem):
        calc_max_win(bet, self.ht_wins, self.sub_wins)

    def get_bets_selections_win(self):
        # iterate throgh bets and calcualte every selection win
        for bet in self.bets:
            # check the market and calculate selections win
            if bet.market == "Heads and Tails":
                self.calc_ht_selections_win(bet)
            else:
                self.calc_win_selections_win(bet)
        # sort items
        self.s_wins = dict(sorted(self.s_wins.items(), key=lambda x: x[1]))
        if len(self.unselected) > 1:
            self.unselected.sort()
        return self.s_wins


class GenerateResult:
    def __init__(
        self,
        # selections_win: SelectionsWin,
        max_net: int,
        bets: list[BetItem],
        jackpot_selections: list[int],
        jackpot_amount: float,
    ) -> None:
        # self.s_wins = selections_win.s_wins
        # self.sub_wins = selections_win.sub_wins
        # self.s_wins_cpy = selections_win.s_wins.copy()
        self.selection: list[int] = []
        self.max_net = max_net
        self.max_net_with_jackpot = max_net + jackpot_amount
        self.net = 0
        self.bets = bets
        self.nums = [str(n) for n in range(1, 81)]
        # self.unselected: list[int] = selections_win.unselected
        self.unselected = []
        self.jackpot_selections = set(map(int, jackpot_selections))
        self.jackpot_amount = jackpot_amount
        self.gen_result()

    # def get_total_win(self, temp_s: set, selections: set) -> float:
    #     total = 0
    #     subs = defaultdict(list)
    #     merged_s = temp_s.copy()
    #     for s in selections:
    #         merged_s.add(s)
    #     merged_s = sorted(merged_s)
    #     combs = []
    #     for i in range(1, len(merged_s) + 1):
    #         combs += list(combinations(merged_s, i))

    #     for c in combs:
    #         id = ",".join(c)
    #         win = self.s_wins.get(id, 0)
    #         total += win
    #         subs[str(len(c))].append(id)
    #         for k, v in subs.items():
    #             if k == str(len(c)):
    #                 continue
    #             for sub_id in v:
    #                 sub_win = self.sub_wins.get(f"{id}|{sub_id}", 0)
    #                 total = total - sub_win

    #     return total

    # def get_num(self, temp_s: set, count: int, s_wins: list):
    #     for s in s_wins:
    #         selections = s.split(",")
    #         if len(selections) + len(temp_s) > 5:
    #             break
    #         temp_net = self.get_total_win(temp_s, selections)
    #         self.net = temp_net
    #         if temp_net <= self.max_net:
    #             for s in selections:
    #                 temp_s.add(s)
    #         if temp_net > self.max_net or len(temp_s) >= count:
    #             break
    #     return temp_s

    # def get_selections_from_max(self):
    #     selections = []
    #     diff = 0
    #     selection = ""
    #     # initialize diff and selection
    #     for k, v in self.s_wins_cpy.items():
    #         diff = self.max_net - v
    #         selection = k
    #         break
    #     # get min difference with max_net
    #     for k, v in self.s_wins_cpy.items():
    #         temp_diff = self.max_net - v
    #         if temp_diff < diff:
    #             diff = temp_diff
    #             selection = k
    #         selections.append(k)
    #     # if there are more than 1 selections,
    #     if len(selections) > 1:
    #         selection_idx = selections.index(selection)
    #         selections[selection_idx] = selections[0]
    #         selections[0] = selection

    #     return selections

    # def get_selections_from_min(self):
    #     selections = [k for k in self.s_wins_cpy]
    #     return selections

    # def get_lottery_winner(self, tickets: dict) -> str:
    #     # from tickets dict generate list of tickets with exact ratio
    #     # randomize the list and pick one winner
    #     lottery = []
    #     for k, v in tickets.items():
    #         for i in range(v):
    #             lottery.append(k)
    #     random.shuffle(lottery)
    #     winner_idx = random.randint(0, len(lottery) - 1)
    #     lottery_winner = lottery[winner_idx]
    #     return lottery_winner

    def sub_select(self):
        """
        Select numbers from s_win/unselected and remove it from either unselected/s_win
        """
        # iterate sub selections times and select nums
        # temp_s = set()
        # sub = set()
        # lottery_winner = self.get_lottery_winner(tickets={"from_min": 1, "from_max": 8})
        # lottery_winner = "from_max"

        # if lottery_winner == "from_min":
        #     s_wins = self.get_selections_from_min()
        # else:
        #     s_wins = self.get_selections_from_max()

        # for v in self.get_num(sub, 5, s_wins=s_wins):
        #     temp_s.add(v)

        numbers_freq = get_numbers_freq(bets=self.bets)
        temp_s = get_game_selections(
            bets=self.bets, numbers_freq=numbers_freq, max_net=self.max_net
        )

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

    def selections_with_jackpot(self, selections: dict):
        # iteratre through selections and make sure the jackpot selections are present
        for key, selection in selections.items():
            for jk in self.jackpot_selections:
                selections[key].add(jk)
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
        s1 = list(map(int, self.sub_select()))
        selections = {
            "s1": set(s1),
            "s2": set(map(int, self.get_random(20))),
            "s3": set(map(int, self.get_random(20))),
            "s4": set(map(int, self.nums)),
        }
        # add the jackpot numbers to the selections
        if len(self.jackpot_selections) > 0:
            selections = self.selections_with_jackpot(selections)
        best_selection = self.get_best_selection(selections)
        best_selection = list(best_selection)
        # better patterned result
        s = self.clean_selection(best_selection)
        self.selection = s
