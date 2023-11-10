from django.urls import path

from .views import BetDetail, BetList

urlpatterns = [
    path("", BetList.as_view(), name="list-create"),
    path("<int:pk>", BetDetail.as_view(), name="get-update-delete"),
]
