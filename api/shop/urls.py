from django.urls import path

from .views import RecallBet, ShopDetail, ShopList, Summary

urlpatterns = [
    path("", ShopList.as_view(), name="list-create"),
    path("<int:pk>/", ShopDetail.as_view(), name="get-update-delete"),
    path("cashier/summary/", Summary.as_view(), name="summary"),
    path("cashier/recall/", RecallBet.as_view(), name="recall"),
]
