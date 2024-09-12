from abc import ABC, abstractmethod
from typing import Union

from bet.models import BetItem
from shop.models import Jackpot


class BaseResultGenerator(ABC):
    def __init__(
        self,
        bets: list[BetItem],
        max_net: float,
        jackpots: list[Jackpot],
        game_rule: dict,
    ) -> None:
        self.game_rule = game_rule
        self.bets = bets
        self.result: Union[int | list | None] = None
        self.max_net = max_net
        self.jackpots = jackpots
        self.jackpot_selections: set[int] = set()
        self.jackpot_amount = 0
        self.max_net_with_jackpot = max_net + self.jackpot_amount
        self.jackpot_data = None
        self.result = self.gen_result()

    @abstractmethod
    def gen_result(self):
        pass

    @abstractmethod
    @staticmethod
    def get_random_result() -> Union[int, list]:
        pass

    @abstractmethod
    @staticmethod
    def parse_result(result) -> str:
        # return parsed result
        pass
