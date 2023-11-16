import datetime
import random

from game.models import Game, GameInstance


def create_keno_result() -> list:
    nums = [item for item in range(1, 81)]
    picks = []
    for i in range(20):
        rand_pick = random.randint(0, len(nums) - 1)
        picks.append(nums.pop(rand_pick))
    return picks


def parse_result(res: str) -> list:
    res = res.strip()
    if res == "":
        return []
    return [{"value": int(item), "label": item} for item in res.split(",")]


def update_game() -> None:
    keno = Game.objects.get(name="keno")
    # get last keno game of today
    today = datetime.datetime.now(datetime.timezone.utc)
    start_date = datetime.datetime(
        year=today.year, month=today.month, day=today.day, hour=0, minute=0, second=0
    )
    last_game = GameInstance.objects.filter(
        game=keno, created_at__gt=start_date
    ).order_by("-created_at")[:1]
    # check if last game exists, upadte the result
    # if no last game exists just pass to creating
    if not last_game:
        # just pass to creating a new game
        pass
    else:
        last_game = last_game[0]
        rand_results = create_keno_result()
        last_game.result = ",".join(map(str, rand_results))
        last_game.status = "CLOSED"
        last_game.save()
    # create new keno game
    keno.games_today += 1
    keno.save()
    GameInstance.objects.create(game=keno, game_number=keno.games_today)


class Keno:
    game_number = 0
    game_id = 1234
    recent = []
    result = []

    def __init__(self) -> None:
        pass

    def update_results(self):
        Keno.result = self.get_random(1, 80, 20)
        self.recent.insert(0, {"gameNumber": self.game_number, "results": self.result})

    def open_game(self):
        Keno.game_number += 1

    def create(self, r1, r2, r3):
        nums = [item for item in range(r1, r2 + 1)]
        return [{"label": item, "value": item} for item in range(r1, r2 + 1)]
