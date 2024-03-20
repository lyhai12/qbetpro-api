from django.urls import path

from .views import (
    GameDetail,
    GameInstanceDetail,
    GameInstanceList,
    GameList,
    GameResult,
    OpenGame,
    RecentGame,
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
]
