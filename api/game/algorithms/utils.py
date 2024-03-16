import math
from random import randint, shuffle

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


def get_lottery_winner(tickets: dict) -> str:
    # from tickets dict generate list of tickets with exact ratio
    # randomize the list and pick one winner
    lottery = []
    for k, v in tickets.items():
        for i in range(v):
            lottery.append(k)
    shuffle(lottery)
    winner_idx = randint(0, len(lottery) - 1)
    lottery_winner = lottery[winner_idx]
    return lottery_winner


def get_new_wait_index(wait_index, temperature):
    # TODO: this should be adjusted dynamically
    lottery_data = {
        "1": 2,
        "2": 3,
        "3": 2,
        "4": math.ceil(2 * temperature),
    }
    lottery_data[str(wait_index)] = 0
    new_wait_index = int(get_lottery_winner(lottery_data))
    return new_wait_index


def get_max_net(
    r1: int,
    r2: int,
    temp_r: float,
    temperature: float,
    l_stake: float,
    l_win: float,
    l_jackpot_total: float,
    c_stake: float,
    wait_index: int,
    streak_amount: float,
) -> float:
    # TODO: get avg bet amount
    avg_bet_amount = 160
    # handle when l_stake is zero
    if l_stake == 0:
        # if c_stake < avg_bet_amont, multiply it
        c_avg_r = c_stake / avg_bet_amount
        if c_avg_r >= 1:
            return c_stake, wait_index
        max_net = c_stake * ((1 - c_avg_r) * 4)
        return max_net, wait_index

    r_c_l_stake = c_stake / l_stake
    avg_r = ((r1 + r2) / 2) / 100

    slow_growth = 4 * (1 - r_c_l_stake)
    if slow_growth < 1:
        slow_growth = 1
    if r_c_l_stake < 1.5:
        avg_r = avg_r - (avg_r * r_c_l_stake * slow_growth)

    end_balance = l_stake + l_jackpot_total - l_win
    offset = end_balance - (l_stake * avg_r)

    retened = offset / l_stake

    # alpha should be dynamic and it dectates for negative or positive retention
    alpha = 0
    multiplier = 3
    if r_c_l_stake < 0:
        multiplier = multiplier * r_c_l_stake
    if retened > 0:
        alpha = retened * multiplier

    # this will throw it to negative side from the avg_r
    offset = offset + (l_stake * alpha)

    # know the ratio between l_stake and c_stake
    pos_offset = abs(offset)
    c_max_net = c_stake - (temp_r * c_stake)
    offset_value = 0
    new_wait_index = wait_index
    # add % of offset based on max_net and current total_stake
    # 0.85 is taken in order preserve sim
    if pos_offset != 0:
        r_offset = c_stake / pos_offset
        if r_offset < 1:
            if offset < 0:
                # if offset negative, mitigate it within three rounds
                offset_value = offset * 0.3
            else:
                offset_value = offset
        else:
            offset_value = offset

    max_net = c_max_net + offset_value
    # if there is a streak activation, return mac_net
    if streak_amount > 0:
        if max_net < 0:
            max_net = int(0.4 * c_stake) + streak_amount
        else:
            max_net += streak_amount
        new_wait_index = get_new_wait_index(wait_index, temperature)
        return max_net, new_wait_index

    # calculate minimum max_net
    if temperature < 0.5:
        min_max_net = (0.5 - temperature) * c_max_net * wait_index
    else:
        min_max_net = (1 - temperature) * c_max_net * wait_index

    if max_net < min_max_net or max_net < 0:
        lottery_winner = get_lottery_winner({"no_winner": 0, "little_winner": 1})
        if lottery_winner == "little_winner":
            if max_net < 0:
                max_net = int(0.35 * c_stake)
            else:
                max_net = int(0.4 * c_stake) + max_net * temp_r
        else:
            max_net = 0
    else:
        new_wait_index = get_new_wait_index(wait_index, temperature)
    return max_net, new_wait_index


def get_temperature(
    avg_bets_count: int, max_bets_count: int, c_bets_count: int
) -> float:
    temp = 0
    # find out where does current bets count lay, lower or higher then avg
    # if c_bets lay higher than the avg, make int temp=0.5 else leave it at 0
    if c_bets_count == 0:
        return 0
    if c_bets_count >= avg_bets_count:
        temp = 0.5
    # get the difference between the avg and other end
    # then dived the diff with 5, max value should not go over 5
    # divide the resulting value by 10 and add it to the temp
    offset = 0
    if c_bets_count >= avg_bets_count:
        diff = max_bets_count - avg_bets_count
        # if diff 0 which means max bets count equals avg bts
        if diff == 0:
            return 1
        section = diff / 5
        c_diff = c_bets_count - avg_bets_count
        # if c_diff is 0 it means c_bets is equal to avg bets
        if c_diff == 0:
            return 0.5
        c_diff_section = c_diff / section
        if c_diff_section >= 5:
            offset = 0.5
        else:
            offset = c_diff_section / 10
    else:
        diff = avg_bets_count - 1
        # if diff 0 which means min bets count equals avg bts
        if diff <= 0:
            return 0
        section = diff / 5
        c_diff = c_bets_count - 1
        # if c_diff is 0 it means c_bets is equal to avg bets
        if c_diff <= 0:
            return 0
        c_diff_section = c_diff / section
        if c_diff_section >= 5:
            offset = 0.5
        else:
            offset = c_diff_section / 10

    temp += offset
    return temp


def get_retaintion(r1: int, r2: int, temperature: float) -> float:
    # retaintion value based on game temperature
    # avg_bets_count should be by game that have atleast 1 bet item
    r_diff = r2 - r1
    r = r1
    r = r + (r_diff * temperature)
    return r / 100
