from django.urls import path

from .views import Login, Logout, PermissionList

urlpatterns = [
    path("login/", Login.as_view(), name="login"),
    path("logout/", Logout.as_view(), name="logout"),
    path("permissions/", PermissionList.as_view(), name="list-create"),
    path("permissions/<int:pk>/", PermissionList.as_view(), name="get-update-delete"),
]
