import json
import os
from decimal import Decimal

from bet.models import BetItem
from config.settings import BASE_DIR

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


class SpinResult:
    @staticmethod
    def is_result_in_nums(result: int, picks: list[str]) -> bool:
        nums = picks.split("/")
        if str(result) in nums:
            return True
        return False

    @staticmethod
    def get_result_Win(bet: BetItem, result: int) -> Decimal:
        win = 0
        if int(bet.picks) == result:
            win = bet.stake * spin_odds["Win"]
        return win

    @staticmethod
    def get_result_Dozens(bet: BetItem, result: int) -> Decimal:
        win = 0
        if bet.picks == "1st 12":
            if result >= 1 and result <= 12:
                win = bet.stake * spin_odds["Dozens"]
        elif bet.picks == "2nd 12":
            if result >= 13 and result <= 24:
                win = bet.stake * spin_odds["Dozens"]
        elif bet.picks == "3rd 12":
            if result >= 25 and result <= 36:
                win = bet.stake * spin_odds["Dozens"]
        return win

    @staticmethod
    def get_result_Column(bet: BetItem, result: int) -> Decimal:
        win = 0
        if result in col_data[bet.picks]:
            win = bet.stake * spin_odds["Column"]
        return win

    @staticmethod
    def get_result_HighLow(bet: BetItem, result: int) -> Decimal:
        win = 0
        if bet.picks == "High" and result >= 19:
            win = bet.stake * spin_odds["HighLow"]
        elif bet.picks == "Low" and result <= 18 and result >= 1:
            win = bet.stake * spin_odds["HighLow"]
        return win

    @staticmethod
    def get_result_OddEven(bet: BetItem, result: int) -> Decimal:
        win = 0
        if bet.picks == "Even" and result % 2 == 0:
            win = bet.stake * spin_odds["OddEven"]
        if bet.picks == "Odd" and result % 2 != 0:
            win = bet.stake * spin_odds["OddEven"]
        return win

    @staticmethod
    def get_result_Color(bet: BetItem, result: int) -> Decimal:
        win = 0
        if bet.picks == colors[str(result)]:
            win = bet.stake * spin_odds["Color"]
        return win

    @staticmethod
    def get_result_Split(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["Split"]
        return win

    @staticmethod
    def get_result_3Line(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["3Line"]
        return win

    @staticmethod
    def get_result_Corner(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["Corner"]
        return win

    @staticmethod
    def get_result_4(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["4"]
        return win

    @staticmethod
    def get_result_Six(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["Six"]
        return win

    @staticmethod
    def get_result_Sectors(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["Sectors"]
        return win

    @staticmethod
    def get_result_Neighbors(bet: BetItem, result: int) -> Decimal:
        win = 0
        if SpinResult.is_result_in_nums(result, bet.picks):
            win = bet.stake * spin_odds["Neighbors"]
        return win
