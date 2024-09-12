from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import Login, Logout, ModulesList, PermissionDetail, PermissionList

urlpatterns = [
    path("login/", Login.as_view(), name="login"),
    path("refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("logout/", Logout.as_view(), name="logout"),
    path("permissions/", PermissionList.as_view(), name="permissions-list-create"),
    path(
        "permissions/<int:pk>/", PermissionDetail.as_view(), name="permissions-detail"
    ),
    path("modules/", ModulesList.as_view(), name="modules-list-create"),
]
