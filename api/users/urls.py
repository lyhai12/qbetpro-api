from django.urls import path

from .views import RoleDetail, RoleList, UserDetail, UserList

urlpatterns = [
    path("", UserList.as_view(), name="list-create"),
    path("<int:pk>/", UserDetail.as_view(), name="get-update-delete"),
    path("roles/", RoleList.as_view(), name="list-create"),
    path("roles/<int:pk>/", RoleDetail.as_view(), name="get-update-delete"),
]
