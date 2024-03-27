from random import randint

from bet.models import BetItem
from shop.models import Jackpot

from .base import BaseResultGenerator


class SpinResultGenerator(BaseResultGenerator):
    def __init__(
        self, bets: list[BetItem], max_net: float, jackpots: list[Jackpot]
    ) -> None:
        super().__init__(bets=bets, max_net=max_net, jackpots=jackpots)

    def gen_result(self) -> int:
        # calculate total win for each result 0-36
        # choose the one that's closer to max_net
        result = randint(0, 36)
        return result

    @staticmethod
    def get_random_result() -> int:
        result = randint(0, 36)
        return result

    @staticmethod
    def parse_result(result) -> str:
        return str(result)
