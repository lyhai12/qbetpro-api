from random import randint, shuffle


def get_lottery_winner(tickets: dict) -> str:
    # from tickets dict generate list of tickets with exact ratio
    # randomize the list and pick one winner
    lottery = []
    for k, v in tickets.items():
        for _ in range(v):
            lottery.append(k)
    shuffle(lottery)
    winner_idx = randint(0, len(lottery) - 1)
    lottery_winner = lottery[winner_idx]
    return lottery_winner


def get_new_wait_index(wait_index: int, temperature: float) -> int:
    # TODO: this should be adjusted dynamically
    lottery_data = {
        "1": 2,
        "2": 4,
        "3": 2,
        "4": 0,
    }
    if wait_index >= 1 and wait_index <= 4:
        lottery_data[str(wait_index)] = 0
    new_wait_index = int(get_lottery_winner(lottery_data))
    return new_wait_index


def get_temperature_by_count(
    avg_bets_count: int, max_bets_count: int, c_bets_count: int
) -> float:
    temp = 0.0
    # find out where does current bets count lay, lower or higher then avg
    # if c_bets lay higher than the avg, make int temp=0.5 else leave it at 0
    if c_bets_count == 0:
        return 0
    if c_bets_count >= avg_bets_count:
        temp = 0.5
    # get the difference between the avg and other end
    # then dived the diff with 5, max value should not go over 5
    # divide the resulting value by 10 and add it to the temp
    offset = 0.0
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


def get_temperature_by_stake(
    avg_stake: float, max_stake: float, min_stake: float, c_stake: float
) -> float:
    temp = 0.0
    # find out where does current bets stake lay, lower or higher then avg
    # if c_bets lay higher than the avg, make int temp=0.5 else leave it at 0
    if c_stake == 0:
        return 0
    if c_stake >= avg_stake:
        temp = 0.5
    # get the difference between the avg and other end
    # then dived the diff with 5, max value should not go over 5
    # divide the resulting value by 10 and add it to the temp
    offset = 0.0
    if c_stake >= avg_stake:
        diff = max_stake - avg_stake
        # if diff 0 which means max_stake = avg_stake = c_stake
        if diff == 0:
            return 1
        section = diff / 5
        c_diff = c_stake - avg_stake
        # if c_diff is 0 it means c_stake = avg_stake
        if c_diff == 0:
            return 0.5
        c_diff_section = c_diff / section
        if c_diff_section >= 5:
            offset = 0.5
        else:
            offset = c_diff_section / 10
    else:
        diff = avg_stake - min_stake
        # if diff 0 which means min_stake = bts
        if diff <= 0:
            return 0
        section = diff / 5
        c_diff = c_stake - min_stake
        # if c_diff is 0 it means c_stake is = avg_stake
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
    r = r1 + (r_diff * temperature)
    return r / 100


def get_pattern_index(p: list, val: int) -> int:
    if val <= 0:
        return 0
    length = len(p)
    index = int(val % length)
    return index


def get_treasure_index(treasures: list, total: float) -> tuple[float, int, int]:
    gold_sum = 0
    iterations = 0
    while True:
        for index, gold in enumerate(treasures):
            gold_sum += gold
            if gold_sum >= total:
                return gold_sum, index, iterations
        # to not get it stuck in the while loop
        if gold_sum <= 0:
            return gold_sum, 0, iterations
        iterations += 1
