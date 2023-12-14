import math

from .bet_item import BetItem
from .keno import Keno


def calc_game_turnover(game: Keno, bets: list[BetItem]):
    stake = 0
    win = 0
    for bet in bets:
        stake += int(bet.stake)
        win += game.calc_win(bet)
    if stake == 0:
        r = 100
    else:
        r = (stake - win) / stake
        r = math.floor(r * 100)
    return {"stake": stake, "win": win, "retaintion": r}


def get_max_net(r, l_stake, l_win, c_stake) -> float:
    offset = (l_stake - l_win) - (l_stake * r)
    c_max_net = c_stake - (r * c_stake)
    # add % of offset based on max_net and current total_stake
    max_net = c_max_net + (offset * r)
    return max_net


def get_retaintion(
    r1: int,
    r2: int,
    avg_bets_count: int,
    max_bets_count: int,
    c_bets_count: int,
) -> float:
    # retaintion value based on game temprature
    # avg_bets_count should be by game that have atleast 1 bet item
    r_diff = r2 - r1
    r_mid = r_diff / 2
    r = r1
    if avg_bets_count == 0:
        return r

    if c_bets_count >= avg_bets_count:
        r += r_mid
        # get number of games whith bets count greater than the current value
        if c_bets_count >= max_bets_count:
            offset_r = 1
        else:
            offset_r = c_bets_count / max_bets_count
        r = r + (r_mid * offset_r)
    else:
        offset_r = c_bets_count / avg_bets_count
        r = r + (r_mid * offset_r)
    return r / 100
