from game.algorithms.utils import (
    get_lottery_winner,
    get_new_wait_index,
    get_pattern_index,
    get_treasure_index,
)
from game.models import GameState

game_patterns = {
    "sm_wins": [1, 2, 1, 3, 1, 2, 2, 1, 3, 2],
    "md_wins": [1, 2, 2, 3, 2, 2, 3, 2, 2, 4],
    "lg_wins": [2, 2, 2, 4, 2, 2, 4, 2, 2, 5],
    "xl_wins": [2, 3, 3, 5, 3, 3, 5, 3, 3, 5],
}


class GameMode:
    @staticmethod
    def quick_wins(
        r1: int,
        r2: int,
        temp_r: float,
        temperature: float,
        l_stake: float,
        l_win: float,
        l_jackpot_total: float,
        c_stake: float,
        g_state: GameState,
        avg_stake: float,
    ) -> float:
        # TODO: dynamic minimum temperature based on shop
        if temperature >= 0.65:
            g_state.streak_count += 1
        g_state.streak_amount += int(c_stake * 0.05)
        wait_index = g_state.wait_index
        # TODO: get avg bet amount
        avg_bet_amount = avg_stake if avg_stake != 0 else 140
        # handle when l_stake is zero
        if l_stake == 0:
            # if c_stake < avg_bet_amont, multiply it
            c_avg_r = c_stake / avg_bet_amount
            if c_avg_r >= 1:
                return c_stake
            max_net = c_stake * ((1 - c_avg_r) * 4)
            return max_net
        avg_r = ((r1 + r2) / 2) / 100

        # TODO: implement it
        # epoch_stake = avg_stake * 80
        # l_stake = epoch_stake % l_stake
        # l_win = (epoch_stake - (epoch_stake * avg_r)) % l_win

        r_c_l_stake = c_stake / l_stake
        slow_growth = 4 * (1 - r_c_l_stake)
        if slow_growth < 1:
            slow_growth = 1
        if r_c_l_stake < 1.5:
            avg_r = avg_r - (avg_r * r_c_l_stake * slow_growth)

        end_balance = l_stake + l_jackpot_total - l_win
        offset = end_balance - (l_stake * avg_r)

        retened = offset / l_stake

        # alpha should be dynamic and it dectates for negative or positive retention
        alpha = 0.0
        multiplier = 3.0
        if r_c_l_stake < 0:
            multiplier = multiplier * r_c_l_stake
        if retened > 0:
            alpha = retened * multiplier

        # this will throw it to negative side from the avg_r
        offset = offset + (l_stake * alpha)

        # know the ratio between l_stake and c_stake
        pos_offset = abs(offset)
        c_max_net = c_stake - (temp_r * c_stake)
        offset_value = 0.0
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

    @staticmethod
    def alpha(
        r1: int,
        r2: int,
        temp_r: float,
        temperature: float,
        l_stake: float,
        l_win: float,
        l_jackpot_total: float,
        c_stake: float,
        g_state: GameState,
        avg_stake: float,
    ) -> float:
        # init data
        # TODO: dynamic minimum temperature based on shop
        if temperature >= 0.65:
            g_state.streak_count += 1
        g_state.streak_amount += int(c_stake * 0.05)
        round_stake = float(g_state.round_stake)
        wait_index = g_state.wait_index
        avg_bet_amount = avg_stake if avg_stake >= round_stake else round_stake
        max_offset = avg_bet_amount * g_state.bep_round
        pattern = game_patterns[g_state.pattern]
        avg_r = ((r1 + r2) / 2) / 100
        end_balance = l_stake + l_jackpot_total - l_win
        offset = end_balance - (l_stake * avg_r)
        pos_offset = abs(offset)
        c_max_net = c_stake - (temp_r * c_stake)
        offset_value = 0.0
        # max_offset should not go beyond the limit, also considering curent stake
        if (max_offset + c_max_net + offset) < 0:
            max_offset = 0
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

        # if there is a streak activation, return max_net
        if g_state.streak_count >= g_state.streak_activation_point:
            streak_amount = float(g_state.streak_amount)
            g_state.streak_count = 0
            g_state.streak_amount = 0
            if max_net < 0:
                max_net = int(0.4 * c_stake) + streak_amount
            else:
                max_net += streak_amount
            g_state.p_index += 1
            g_state.wait_index = pattern[get_pattern_index(pattern, g_state.p_index)]
            return max_net

        # minimum max_net
        min_max_net = round_stake * wait_index
        mx_temp = temperature
        if mx_temp >= 0.6:
            mx_temp = 1
        else:
            mx_temp += 0.4
        bonus = mx_temp * max_offset
        if max_net < min_max_net and (max_net + bonus) >= min_max_net:
            # access sth from max_offset since there are players
            max_net += bonus
        if max_net < min_max_net or max_net < 0:
            lottery_winner = get_lottery_winner({"no_winner": 0, "little_winner": 1})
            if lottery_winner == "little_winner":
                if max_net < 0:
                    max_net = int(0.35 * c_stake)
                else:
                    max_net = int(0.2 * c_stake) + (max_net * 0.2)
            else:
                max_net = 0
        else:
            g_state.p_index += 1
            g_state.wait_index = pattern[get_pattern_index(pattern, g_state.p_index)]
        return max_net

    @staticmethod
    def treasure_hunt(
        r1: int,
        r2: int,
        temp_r: float,
        temperature: float,
        l_stake: float,
        l_win: float,
        l_jackpot_total: float,
        c_stake: float,
        g_state: GameState,
        avg_stake: float,
    ) -> float:
        win = 0.0
        treasures = [100, 50, 200, 100, 1000, 400, 700]
        avg_r = ((r1 + r2) / 2) / 100
        prev_stake = l_stake + l_jackpot_total
        prev_actual_win = l_win
        prev_expected_win = prev_stake - (prev_stake * avg_r)
        # offset = prev_expected_win - prev_actual_win
        current_win = c_stake - (c_stake * temp_r)
        current_expected_win = prev_expected_win + current_win

        prev_t_sum, prev_t_index, prev_t_iter = get_treasure_index(
            treasures=treasures, total=prev_actual_win
        )
        cur_t_sum, cur_t_index, cur_t_iter = get_treasure_index(
            treasures=treasures, total=current_expected_win
        )
        # should it access the next treasure
        # if current expected win sum greater than cur_t_sum,
        # which means there are transaction worth accessing the next treasure
        access_next_treasure = (
            cur_t_sum - (treasures[cur_t_index] * 0.8) - current_expected_win
        ) <= 0
        if access_next_treasure:
            win = cur_t_sum - prev_actual_win
        # handle when win <= 0
        if win <= 0:
            pass
        return win
