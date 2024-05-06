from django.urls import path

from .views import (
    JackpotDetail,
    JackpotList,
    RecallBet,
    ReportList,
    ShopDashboard,
    ShopDetail,
    ShopList,
    Summary,
)

urlpatterns = [
    path("", ShopList.as_view(), name="shop-list-create"),
    path("<int:pk>/", ShopDetail.as_view(), name="shop-detail"),
    path("cashier/summary/", Summary.as_view(), name="shop-summary"),
    path("cashier/recall/", RecallBet.as_view(), name="shop-recall"),
    path("<int:shop>/jackpots/", JackpotList.as_view(), name="jackpot-list-create"),
    path(
        "<int:shop>/jackpots/<int:pk>/",
        JackpotDetail.as_view(),
        name="jackpot-detail",
    ),
    path(
        "<int:shop>/dashboard/",
        ShopDashboard.as_view(),
        name="shop-dashboard",
    ),
    path(
        "reports/",
        ReportList.as_view(),
        name="reports",
    ),
]
