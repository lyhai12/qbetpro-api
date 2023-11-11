from django.urls import path

from .views import GameDetail, GameInstanceDetail, GameInstanceList, GameList

urlpatterns = [
    path("", GameList.as_view(), name="list-create"),
    path("<int:pk>/", GameDetail.as_view(), name="get-update-delete"),
    path("game-instances/", GameInstanceList.as_view(), name="list-create"),
    path(
        "game-instances/<int:pk>/",
        GameInstanceDetail.as_view(),
        name="get-update-delete",
    ),
]
