from django.urls import path

from .views import (
    JackpotDetail,
    JackpotList,
    RecallBet,
    ShopDashboard,
    ShopDetail,
    ShopList,
    Summary,
)

urlpatterns = [
    path("", ShopList.as_view(), name="list-create"),
    path("<int:pk>/", ShopDetail.as_view(), name="get-update-delete"),
    path("cashier/summary/", Summary.as_view(), name="summary"),
    path("cashier/recall/", RecallBet.as_view(), name="recall"),
    path("<int:shop>/jackpots/", JackpotList.as_view(), name="list-create"),
    path(
        "<int:shop>/jackpots/<int:pk>/",
        JackpotDetail.as_view(),
        name="get-update-delete",
    ),
    path(
        "<int:shop>/dashboard/",
        ShopDashboard.as_view(),
        name="get",
    ),
]
