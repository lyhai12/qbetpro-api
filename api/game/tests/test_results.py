import json
from typing import Optional

from bet.models import Bet
from django.conf import settings
from game.result_generators import KenoResultGenerator, SpinResultGenerator


def get_rule(file_path: str) -> dict:
    with open(f"{settings.BASE_DIR}/game/rules/{file_path}", "r") as file:
        raw = file.read()
        rule = json.loads(raw)
    return rule


def check_keno_unique_picks(result: list[int]) -> bool:
    init_len = len(result)
    unique = set(result)
    return len(unique) == init_len


def check_keno_pick_range(result: list[int], left: int, right: int) -> bool:
    for p in result:
        if p < left or p > right:
            raise ValueError("Keno pick out of range.")
    return True


def validate_keno_result(result: Optional[list[int]]) -> None:
    if result is None:
        raise TypeError()
    # length and check unique picks
    assert len(result) == 20
    assert check_keno_unique_picks(result)
    assert check_keno_pick_range(result, 1, 80)


def validate_spin_result(result: Optional[int]) -> None:
    if result is None:
        raise TypeError()
    # should be between 0 and 36
    assert result >= 0 and result <= 36


def test_keno_generator() -> None:
    # generate random result
    random_r = KenoResultGenerator.get_random_result()
    validate_keno_result(random_r)
    bets: list[Bet] = []
    k_r = KenoResultGenerator(bets, 100.00, [], get_rule("keno/default.json"))
    r = k_r.result
    if isinstance(r, int):
        return
    validate_keno_result(r)


def test_spin_generator() -> None:
    # generate random result
    random_r = SpinResultGenerator.get_random_result()
    validate_spin_result(random_r)
    bets: list[Bet] = []
    s_r = SpinResultGenerator(bets, 100.00, [], get_rule("spin/default.json"))
    r = s_r.result
    if isinstance(r, list):
        return
    validate_spin_result(r)
