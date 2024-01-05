from datetime import datetime

from bet.models import BetItem
from game.algorithms.keno import get_bets_max_win_and_count_without_ht
from shop.models import Jackpot


def get_jackpot_bet(bet_items: list[BetItem], bets_count: dict) -> BetItem:
    # return the bet item that was placed at first
    selected_bet_item = None
    for bet_item in bet_items:
        if bets_count[bet_item.picks] == 1:
            if selected_bet_item is None:
                selected_bet_item = bet_item
            else:
                if bet_item.created_at < selected_bet_item.created_at:
                    selected_bet_item = bet_item
    return selected_bet_item


def select_jackpot(jackpots: Jackpot, bet_items: list[BetItem], temperature: float):
    """Select a jackpot or return none value

    Args:
        jackpots (Jackpot): _description_
        bet_items (list[BetItem]): _description_
    """
    # params to selct a jackpot: win amount, bet created at, temperature
    # return the jackpot selected and jackpot values
    selected_jackpot = None
    selected_nums = []
    # if there is no jackpot return
    if len(jackpots) == 0:
        return selected_jackpot, selected_nums
    bets_max_win, bets_count = get_bets_max_win_and_count_without_ht(bet_items)
    # if temperature is lower than average don't access jackpots

    # ignore temprature for now
    # if temperature < 0.5:
    #     return selected_jackpot, selected_nums

    for jackpot in jackpots:
        # check if jackpot amount is found in bets_max_win
        str_amount = str(int(jackpot.amount))
        if str_amount in bets_max_win:
            jk = get_jackpot_bet(bets_max_win[str_amount], bets_count)
            if jk is None:
                return selected_jackpot, selected_nums
            selected_jackpot = jackpot
            selected_nums = jk.picks.split(",")
            return selected_jackpot, selected_nums

    return selected_jackpot, selected_nums
