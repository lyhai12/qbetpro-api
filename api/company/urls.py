from django.urls import path

from .views import CompanyDetail, CompanyList

urlpatterns = [
    path("", CompanyList.as_view(), name="list-create"),
    path("<int:pk>/", CompanyDetail.as_view(), name="get-update-delete"),
]
