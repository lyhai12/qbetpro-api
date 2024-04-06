from abc import ABC, abstractmethod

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
        self.result = None
        self.max_net = max_net
        self.jackpots = jackpots
        self.jackpot_selections = set()
        self.jackpot_amount = 0
        self.max_net_with_jackpot = max_net + self.jackpot_amount
        self.jackpot_data = None
        self.result = self.gen_result()

    @abstractmethod
    def gen_result(self):
        pass

    @abstractmethod
    def get_random_result(self):
        pass

    @abstractmethod
    def parse_result(self) -> str:
        # return parsed result
        pass
