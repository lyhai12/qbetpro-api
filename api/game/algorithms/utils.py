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


def get_max_net(r1, r2, temp_r, l_stake, l_win, c_stake) -> float:
    avg_r = (r1 + r2 / 2) / 100
    offset = (l_stake - l_win) - (l_stake * avg_r)
    pos_offset = abs(offset)
    c_max_net = c_stake - (temp_r * c_stake)
    offset_value = 0
    # add % of offset based on max_net and current total_stake
    # 0.2 is taken in order to mitigate offset within 5 games
    if pos_offset != 0:
        r_offset = c_stake / pos_offset
        if r_offset < 1:
            offset_value = (r_offset * 0.2) * offset
        else:
            if r_offset > 5:
                offset_value = offset
            else:
                offset_value = offset * r_offset / 5

    max_net = c_max_net + offset_value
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
