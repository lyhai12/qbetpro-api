from django.urls import path

from .views import BetDetail, BetItemDetail, BetItemList, BetList

urlpatterns = [
    path("", BetList.as_view(), name="list-create"),
    path("<int:pk>/", BetDetail.as_view(), name="get-update-delete"),
    path("bet-items/", BetItemList.as_view(), name="list-create"),
    path("bet-items/<int:pk>/", BetItemDetail.as_view(), name="get-update-delete"),
]
