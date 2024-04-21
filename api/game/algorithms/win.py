from game.algorithms.utils import get_lottery_winner, get_new_wait_index
from game.models import GameState


def default_max_win(
    r1: int,
    r2: int,
    temp_r: float,
    temperature: float,
    l_stake: float,
    l_win: float,
    l_jackpot_total: float,
    c_stake: float,
    g_state: GameState,
) -> float:
    wait_index = g_state.wait_index
    # TODO: get avg bet amount
    avg_bet_amount = 160
    # handle when l_stake is zero
    if l_stake == 0:
        # if c_stake < avg_bet_amont, multiply it
        c_avg_r = c_stake / avg_bet_amount
        if c_avg_r >= 1:
            return c_stake
        max_net = c_stake * ((1 - c_avg_r) * 4)
        return max_net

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
    if g_state.streak_count >= g_state.streak_activation_point:
        streak_amount = float(g_state.streak_amount)
        g_state.streak_count = 0
        g_state.streak_amount = 0
        if max_net < 0:
            max_net = int(0.4 * c_stake) + streak_amount
        else:
            max_net += streak_amount
        new_wait_index = get_new_wait_index(wait_index, temperature)
        g_state.wait_index = new_wait_index
        return max_net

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
    g_state.wait_index = new_wait_index
    return max_net
