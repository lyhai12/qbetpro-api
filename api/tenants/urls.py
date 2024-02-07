from django.urls import path

from .views import TenantDetail, TenantList

urlpatterns = [
    path("", TenantList.as_view(), name="tenant-list-create"),
    path("<int:pk>/", TenantDetail.as_view(), name="tenant-detail"),
]
