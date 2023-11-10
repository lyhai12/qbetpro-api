from django.urls import path

from .views import GameDetail, GameList

urlpatterns = [
    path("", GameList.as_view(), name="list-create"),
    path("<int:pk>", GameDetail.as_view(), name="get-update-delete"),
]
