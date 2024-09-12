from typing import Optional, TypedDict

from bet.models import BetItem
from shop.models import Jackpot


class JackpotDataType(TypedDict):
    jackpot: Optional[Jackpot]
    amount: float
    is_selected: bool
    bet_item: Optional[BetItem]
    selections: Optional[dict]
