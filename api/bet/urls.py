from django.urls import path

from .views import BetDetail, BetItemDetail, BetItemList, BetList, CancelBet, RedeemBet

urlpatterns = [
    path("", BetList.as_view(), name="list-create"),
    path("<int:pk>/", BetDetail.as_view(), name="get"),
    path("<int:pk>/cancel/", CancelBet.as_view(), name="cancel"),
    path("<int:pk>/redeem/", RedeemBet.as_view(), name="redeem"),
    path("bet-items/", BetItemList.as_view(), name="list-create"),
    path("bet-items/<int:pk>/", BetItemDetail.as_view(), name="get-update-delete"),
]
