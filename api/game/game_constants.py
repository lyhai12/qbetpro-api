from django.conf import settings

KENO_CDM = settings.KENO_CDM
GAMES = ["keno", "redkeno", "spin"]
GAME_INIT_NUMS = {"keno": 8000, "redkeno": 9000, "spin": 20000}
