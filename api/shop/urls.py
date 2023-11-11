from django.urls import path

from .views import ShopDetail, ShopList

urlpatterns = [
    path("", ShopList.as_view(), name="list-create"),
    path("<int:pk>/", ShopDetail.as_view(), name="get-update-delete"),
]
