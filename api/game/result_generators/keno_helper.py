import math
import random
from typing import Optional

from bet.models import BetItem
from shop.models import Jackpot

from .custom_types import JackpotDataType


class Keno:
    """
    Class Keno: Keno game
    """

    def __init__(self, game_id: int, number: int, result: list[int], game_rule: dict):
        self.game_id = game_id
        self.number = number
        self.result = result
        self.hte_result = {"HEADS": 0, "TAILS": 0, "EVENS": 0}
        self.game_rule = game_rule
        self.result.sort()
        self.calc_hte_result()

    @staticmethod
    def create_keno_result() -> list:
        nums = [item for item in range(1, 81)]
        picks = []
        for _ in range(20):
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
            self.hte_result["HEADES"] = self.game_rule["Heads and Tails"]["HEADS"]
        elif tails_c > 10:
            self.hte_result["TAILS"] = self.game_rule["Heads and Tails"]["TAILS"]
        else:
            self.hte_result["EVENS"] = self.game_rule["Heads and Tails"]["EVENS"]

    @staticmethod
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
            c = self.count_correct(self.result, picks)
            if c > 0:
                try:
                    odd = self.game_rule["Win"][str(total)][str(c)]
                except KeyError:
                    odd = 0
                win = odd * int(bet.stake)
                return win
            return 0


class KenoAlg1:
    def __init__(self, game_rule: dict) -> None:
        self.game_rule = game_rule

    def get_numbers_freq(self, bets: list[BetItem]):
        # returns frequency off every selected number
        numbers_freq = {}
        # initialize with 0 freq for all
        for i in range(1, 81):
            numbers_freq[str(i)] = 0
        for bet in bets:
            if bet.market != "Win":
                continue
            selections = bet.picks.split(",")
            for s in selections:
                numbers_freq[s] += 1
        return numbers_freq

    def get_game_selections(
        self,
        bets: list[BetItem],
        numbers_freq: dict,
        max_net: float,
        jackpots: list[Jackpot],
    ):
        candidates = []
        no_win_numbers = set()
        no_win_bets = []
        unselected_numbers = [k for k, v in numbers_freq.items() if v == 0]
        random.shuffle(unselected_numbers)
        jackpot_data: JackpotDataType = {
            "jackpot": None,
            "amount": 0,
            "is_selected": False,
            "bet_item": None,
            "selections": None,
        }
        for bet in bets:
            if bet.market != "Win":
                continue
            selections = bet.picks.split(",")
            total_len = len(selections)
            unique_count = 0
            unique_selections = []
            for s in selections:
                if numbers_freq[s] == 1:
                    unique_count += 1
                    unique_selections.append(s)
            if unique_count == 0:
                continue
            # shuffle unique selections
            random.shuffle(unique_selections)

            current_bet_odds = self.game_rule["Win"][str(total_len)]
            current_bet_counts = [int(c) for c in current_bet_odds]
            min_count = min(current_bet_counts)
            # if there is no winner in the current bet
            # add it to no_win_numbers and continue to next iteration
            if unique_count < min_count:
                for s in unique_selections:
                    no_win_numbers.add(s)
                continue
            # get win amount for every combination
            wins_and_no_wins = self.get_wins_for_bet(
                unique_selections=unique_selections, bet=bet
            )
            wins = wins_and_no_wins["wins"]
            no_wins = wins_and_no_wins["no_wins"]
            no_win_bets.append({"bet_id": bet.id, "no_wins": no_wins})
            # get one strong candidate that is closer to the max_net
            # check if the bet is jackpot, skip it adding to candidates
            if len(jackpots) > 0 and jackpot_data["is_selected"] is False:
                for jackpot in jackpots:
                    jk_amount = float(jackpot.amount)
                    for win in wins:
                        if win["amount"] == jk_amount:
                            jackpot_data["jackpot"] = jackpot
                            jackpot_data["amount"] = jk_amount
                            jackpot_data["bet_item"] = bet
                            jackpot_data["selections"] = win["selections"]
                            jackpot_data["is_selected"] = True
                            break
                # skip adding jackpot bet to candidates if selected
                if jackpot_data["is_selected"]:
                    continue

            winner_of_winners = self.get_strong_winner(wins=wins, max_net=max_net)
            if winner_of_winners is not None:
                winner_of_winners["bet_id"] = bet.id
                candidates.append(winner_of_winners)

        # pick numbers from candidates
        max_bet_winners_count = int(math.ceil(len(bets) * 0.25))
        game_selections, selected_bet_ids = self.pick_game_selections(
            candidates, max_net, max_bet_winners_count
        )
        # add jackpot selected bet id if present
        if jackpot_data["is_selected"] and jackpot_data["bet_item"] is not None:
            selected_bet_ids.append(jackpot_data["bet_item"].id)

        # add no_wins from not selected bets
        for no_win_bet in no_win_bets:
            if no_win_bet["bet_id"] in selected_bet_ids:
                continue
            for s in no_win_bet["no_wins"]:
                no_win_numbers.add(s)

        # populate remaining selections with no win selections
        game_selections_offset_count = 20 - len(game_selections)
        if game_selections_offset_count < 0:
            game_selections_ls = list(game_selections)
            for _ in range(abs(game_selections_offset_count)):
                game_selections_ls.pop()
            game_selections = set(game_selections_ls)
        elif game_selections_offset_count > 0:
            no_win_numbers_ls = list(no_win_numbers)
            if len(no_win_numbers) >= game_selections_offset_count:
                for _ in range(game_selections_offset_count):
                    game_selections.add(no_win_numbers_ls.pop())
            else:
                for _ in range(len(no_win_numbers_ls)):
                    game_selections.add(no_win_numbers_ls.pop())

        # if it still is not 20 numbers, populate the rest with unselected numbers
        game_selections_offset_count = 20 - len(game_selections)
        if game_selections_offset_count == 0:
            return game_selections, jackpot_data

        if game_selections_offset_count > 0:
            if len(unselected_numbers) >= game_selections_offset_count:
                for _ in range(game_selections_offset_count):
                    game_selections.add(unselected_numbers.pop())
            else:
                for _ in range(len(unselected_numbers)):
                    game_selections.add(unselected_numbers.pop())

        return game_selections, jackpot_data

    def big_winner_selections(
        self,
        candidates: list[dict],
        max_net: float,
        max_bet_winners: int,
        game_selections: set,
        selected_bet_ids,
    ):
        iterations = 0
        while iterations < max_bet_winners:
            iterations += 1
            if len(candidates) == 0:
                break
            diff = max_net - candidates[0]["amount"]
            selected_candidate = candidates[0]
            selected_idx = 0
            for i, c in enumerate(candidates):
                temp_diff = max_net - c["amount"]
                if temp_diff < 0:
                    continue
                if diff < 0:
                    diff = temp_diff
                    selected_candidate = c
                    selected_idx = i
                else:
                    if temp_diff < diff:
                        diff = temp_diff
                        selected_candidate = c
                        selected_idx = i
            if diff < 0:
                break
            # prepare temp_max_net for next iteration
            # half of the remainnig temp_max net to support big winners
            max_net = max_net - selected_candidate["amount"]
            for s in selected_candidate["selections"].split(","):
                game_selections.add(s)
            # add it to selected_bet_ids
            selected_bet_ids.append(selected_candidate["bet_id"])
            # remove selected candidate
            candidates.pop(selected_idx)
        return game_selections, selected_bet_ids, max_net

    def small_winner_selections(
        self,
        candidates: list[dict],
        max_net: float,
        max_bet_winners: int,
        game_selections: set,
        selected_bet_ids: list,
    ):
        iterations = 0
        while iterations < max_bet_winners:
            iterations += 1
            if len(candidates) == 0:
                break
            diff = candidates[0]["small_win"]["amount"]
            selected_candidate = candidates[0]
            selected_idx = 0
            for i, c in enumerate(candidates):
                temp_diff = c["small_win"]["amount"]
                if temp_diff < diff:
                    diff = temp_diff
                    selected_candidate = c
                    selected_idx = i
            if diff > max_net:
                break
            # prepare temp_max_net for next iteration
            # half of the remainnig temp_max net to support big winners
            max_net = max_net - selected_candidate["small_win"]["amount"]
            for s in selected_candidate["small_win"]["selections"].split(","):
                game_selections.add(s)
            # add it to selected_bet_ids
            selected_bet_ids.append(selected_candidate["bet_id"])
            # remove selected candidate
            candidates.pop(selected_idx)
        return game_selections, selected_bet_ids, max_net

    def pick_game_selections(
        self, candidates: list[dict], max_net: float, max_bet_winners: int
    ) -> tuple[set[str], list]:
        game_selections: set[str] = set()
        selected_bet_ids: list[int] = []
        # check if there are no candidates
        if len(candidates) == 0:
            return game_selections, selected_bet_ids

        candidates_copy = candidates.copy()
        # best selections for current game until temp_max_net is less than candidates
        # or it runs for 5 times, selects 5 bets maximum
        game_selections, selected_bet_ids, max_net = self.big_winner_selections(
            candidates=candidates_copy,
            max_net=max_net,
            max_bet_winners=max_bet_winners,
            game_selections=game_selections,
            selected_bet_ids=selected_bet_ids,
        )

        # game_selections, selected_bet_ids, max_net = self.small_winner_selections(
        #     candidates=candidates_copy,
        #     max_net=max_net,
        #     max_bet_winners=max_bet_winners - 1,
        #     game_selections=game_selections,
        #     selected_bet_ids=selected_bet_ids,
        # )

        return game_selections, selected_bet_ids

    def get_strong_winner(self, wins: list, max_net: float) -> Optional[dict]:
        # returns best winner that's closer to max net
        if len(wins) == 0:
            return None
        diff = None
        selected_winner = None
        # initialize diff and selected winner
        for win in wins:
            temp_diff = max_net - win["amount"]
            if temp_diff < 0:
                continue
            diff = temp_diff
            selected_winner = win
            selected_winner["small_win"] = win
            break
        #  check if every winner is negative
        if diff is None or selected_winner is None:
            return None
        for win in wins:
            temp_diff = max_net - win["amount"]
            if temp_diff < 0:
                continue
            if temp_diff < diff:
                diff = temp_diff
                selected_winner = win
                selected_winner["small_win"] = win

        # get small winner
        for win in wins:
            temp_diff = win["amount"]
            if temp_diff <= diff:
                diff = temp_diff
                selected_winner["small_win"] = win

        return selected_winner

    def get_wins_for_bet(self, unique_selections: list[str], bet: BetItem) -> dict:
        win_amounts: dict[str, list] = {"wins": [], "no_wins": []}
        if bet.market != "Win" or len(unique_selections) == 0:
            return win_amounts
        bet_stake = float(bet.stake)
        total_len = len(bet.picks.split(","))
        odds = self.game_rule["Win"][str(total_len)]
        len_unique = len(unique_selections)

        #  get minimum count for win
        current_bet_counts = [int(count) for count in odds]
        if len(current_bet_counts) == 1:
            min_count = current_bet_counts[0]
        else:
            min_count = min(current_bet_counts)

        if len_unique >= min_count:
            no_wins = [unique_selections[i] for i in range(min_count - 1)]
        else:
            no_wins = [unique_selections[i] for i in range(len_unique)]
        win_amounts["no_wins"] = no_wins

        for k, v in odds.items():
            count = int(k)
            if len_unique >= count:
                temp_selections = []
                for i in range(count):
                    temp_selections.append(unique_selections[i])
                amount = bet_stake * v
                id_picks = ",".join(temp_selections)
                win_amounts["wins"].append({"selections": id_picks, "amount": amount})
        return win_amounts
