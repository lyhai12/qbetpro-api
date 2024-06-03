from django.conf import settings

KENO_CDM = settings.KENO_CDM
GAMES = ["keno", "redkeno", "spin", "greyhound", "horse"]
GAME_INIT_NUMS = {
    "keno": 8000,
    "redkeno": 9000,
    "spin": 20000,
    "greyhound": 2000,
    "horse": 1000,
}
RACING_GAMES = ["greyhound", "horse"]
