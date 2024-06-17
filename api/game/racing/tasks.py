import os

from config.celery import app
from game.racing.scrapper import get_game_detail
from game.racing.utils import get_racing_games, update_game_result, update_game_status

GAME_BREAK_START_H = int(os.environ.get("GAME_BREAK_START_H", 19))
GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))


@app.task
def async_get_racing_games(**kwargs):
    """Scrap racing games and update game instances"""
    game_name = kwargs["game_name"]
    get_racing_games(game_name)


@app.task
def async_update_game_status(**kwargs):
    """
    Set game status to OPEN or CLOSED
    updates the result of CLOSED games
    """
    closed_game_instances = update_game_status(game_name="greyhound")
    # celery task to update result of closed game instance
    for g_instance in closed_game_instances:
        async_update_game_result.delay(
            event_id=g_instance.event_id, game_name=g_instance.game.name
        )


@app.task
def async_update_game_result(**kwargs):
    """
    Get the game result and
    Update game instances and bets
    """
    event_id = kwargs["event_id"]
    game_name = kwargs["game_name"]
    # get game result
    detail = get_game_detail(event_id=event_id, game_name=game_name)
    result = detail["Event"]["Race"]["Result"]
    if result is None:
        # TODO: handle and return
        pass
    # update the game result
    update_game_result(game_name=game_name, event_id=event_id, result=result)
