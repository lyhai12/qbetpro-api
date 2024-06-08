import os

from config.celery import app
from game.racing.utils import get_racing_games

GAME_BREAK_START_H = int(os.environ.get("GAME_BREAK_START_H", 19))
GAME_BREAK_END_H = int(os.environ.get("GAME_BREAK_END_H", 3))


@app.task
def async_get_racing_games(**kwargs):
    """Scrap racing games and update game instances"""
    game_name = kwargs["game_name"]
    get_racing_games(game_name)


@app.task
def update_game_status(**kwargs):
    """
    Set game status to OPEN or CLOSED
    updates the result of CLOSED games
    """
    # get open public game and set it to closed

    # open next public game

    # update status of game instances with that event id to closed

    # update status of open game instances to open

    # celery task to update result of closed game instance
    pass


@app.task
def update_game_result(**kwargs):
    """
    Gets the game result
    Updates the game instances and bets
    """
    # get open public game and set it to closed

    # open next public game

    # update status of game instances with that event id to closed

    # update status of open game instances to open

    # celery task to update result of closed game instance
    pass
