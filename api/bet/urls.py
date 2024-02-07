from django.urls import path

from .views import (BetDetail, BetItemDetail, BetItemList, BetList, CancelBet,
                    RedeemBet)

urlpatterns = [
    path("", BetList.as_view(), name="bet-list-create"),
    path("<int:pk>/", BetDetail.as_view(), name="bet-detail"),
    path("<int:pk>/cancel/", CancelBet.as_view(), name="bet-cancel"),
    path("<int:pk>/redeem/", RedeemBet.as_view(), name="bet-redeem"),
    path("bet-items/", BetItemList.as_view(), name="bet-items-list-create"),
    path("bet-items/<int:pk>/", BetItemDetail.as_view(), name="bet-items-detail"),
]
