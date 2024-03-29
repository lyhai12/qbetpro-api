import json
import os

from bet.models import BetItem
from config.settings import BASE_DIR

from .base import BaseResultMarker

spin_odds_path = os.path.join(BASE_DIR, "game/spin_odds.json")
with open(spin_odds_path, "r") as file:
    raw = file.read()
    spin_odds = json.loads(raw)


col_data = {"Col3": [], "Col2": [], "Col1": []}
for i in range(3, 37, 3):
    col_data["Col3"].append(i)
    col_data["Col2"].append(i - 1)
    col_data["Col1"].append(i - 2)

colors = {
    "0": "#008000",
    "1": "Red",
    "2": "Black",
    "3": "Red",
    "4": "Black",
    "5": "Red",
    "6": "Black",
    "7": "Red",
    "8": "Black",
    "9": "Red",
    "10": "Black",
    "11": "Black",
    "12": "Red",
    "13": "Black",
    "14": "Red",
    "15": "Black",
    "16": "Red",
    "17": "Black",
    "18": "Red",
    "19": "Red",
    "20": "Black",
    "21": "Red",
    "22": "Black",
    "23": "Red",
    "24": "Black",
    "25": "Red",
    "26": "Black",
    "27": "Red",
    "28": "Black",
    "29": "Black",
    "30": "Red",
    "31": "Black",
    "32": "Red",
    "33": "Black",
    "34": "Red",
    "35": "Black",
    "36": "Red",
}


class SpinResultMarker(BaseResultMarker):
    def __init__(self, result) -> None:
        super().__init__(result=result)

    def is_result_in_nums(self, bet: BetItem) -> bool:
        nums = bet.picks.split("/")
        if str(self.result) in nums:
            return True
        return False

    def get_result_Win(self, bet: BetItem) -> float:
        win = 0
        if int(bet.picks) == self.result:
            win = float(bet.stake) * spin_odds["Win"]
        return win

    def get_result_Dozens(self, bet: BetItem) -> float:
        win = 0
        if bet.picks == "1st 12":
            if self.result >= 1 and self.result <= 12:
                win = float(bet.stake) * spin_odds["Dozens"]
        elif bet.picks == "2nd 12":
            if self.result >= 13 and self.result <= 24:
                win = float(bet.stake) * spin_odds["Dozens"]
        elif bet.picks == "3rd 12":
            if self.result >= 25 and self.result <= 36:
                win = float(bet.stake) * spin_odds["Dozens"]
        return win

    def get_result_Column(self, bet: BetItem) -> float:
        win = 0
        if self.result in col_data[bet.picks]:
            win = float(bet.stake) * spin_odds["Column"]
        return win

    def get_result_HighLow(self, bet: BetItem) -> float:
        win = 0
        if bet.picks == "19-36" and self.result >= 19:
            win = float(bet.stake) * spin_odds["HighLow"]
        elif bet.picks == "1-18" and self.result <= 18 and self.result >= 1:
            win = float(bet.stake) * spin_odds["HighLow"]
        return win

    def get_result_OddEven(self, bet: BetItem) -> float:
        win = 0
        if bet.picks == "Even" and self.result % 2 == 0:
            win = float(bet.stake) * spin_odds["OddEven"]
        if bet.picks == "Odd" and self.result % 2 != 0:
            win = float(bet.stake) * spin_odds["OddEven"]
        return win

    def get_result_Color(self, bet: BetItem) -> float:
        win = 0
        if bet.picks == colors[str(self.result)]:
            win = float(bet.stake) * spin_odds["Color"]
        return win

    def get_result_Split(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["Split"]
        return win

    def get_result_3Line(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["3Line"]
        return win

    def get_result_Corner(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["Corner"]
        return win

    def get_result_4(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["4"]
        return win

    def get_result_Six(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["Six"]
        return win

    def get_result_Sectors(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["Sectors"]
        return win

    def get_result_Neighbors(self, bet: BetItem) -> float:
        win = 0
        if self.is_result_in_nums(bet):
            win = float(bet.stake) * spin_odds["Neighbors"]
        return win
