from enum import Enum


class Modules(Enum):
    BET = "bet"
    DASHBOARD = "dashboard"
    GAME = "game"
    JACKPOT = "jackpot"
    PERMISSION = "permission"
    ROLE = "role"
    SHOP = "shop"
    USER = "user"


class AdminModules(Enum):
    DASHBOARD = "dashboard"
    PERMISSION = "permission"
    ROLE = "role"
    TENANT = "tenant"
    USER = "user"
