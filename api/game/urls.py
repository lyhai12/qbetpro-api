from django.urls import path

from .views import (
    GameDetail,
    GameInstanceDetail,
    GameInstanceList,
    GameList,
    GameModeList,
    GameResult,
    GameRuleDetail,
    GameRuleList,
    GameStateDetail,
    GameStateList,
    OpenGame,
    RecentGame,
    ShopGameList,
)

urlpatterns = [
    path("", GameList.as_view(), name="game-list-create"),
    path("<int:pk>/", GameDetail.as_view(), name="game-detail"),
    path(
        "game-instances/", GameInstanceList.as_view(), name="game-instance-list-create"
    ),
    path(
        "game-instances/<int:pk>/",
        GameInstanceDetail.as_view(),
        name="game-instance-detail",
    ),
    path("game-rules/", GameRuleList.as_view(), name="game-rule-list-create"),
    path(
        "game-rules/<int:pk>/",
        GameRuleDetail.as_view(),
        name="game-rule-detail",
    ),
    path("game-states/", GameStateList.as_view(), name="game-state-list-create"),
    path(
        "game-states/<int:pk>/",
        GameStateDetail.as_view(),
        name="game-state-detail",
    ),
    path(
        "game-instances/<str:game_name>/<str:shop_name>/open/",
        OpenGame.as_view(),
        name="game-open",
    ),
    path(
        "game-instances/<str:game_name>/<str:shop_name>/result/",
        GameResult.as_view(),
        name="game-result",
    ),
    path(
        "game-instances/<str:game_name>/<str:shop_name>/result/recent/",
        RecentGame.as_view(),
        name="game-result",
    ),
    path("game-modes/", GameModeList.as_view(), name="game-mode-list"),
    path("shop/", ShopGameList.as_view(), name="game-shop-list"),
]
