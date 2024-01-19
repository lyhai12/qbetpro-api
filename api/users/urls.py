from django.urls import path

from .views import Password, Profile, RoleDetail, RoleList, UserDetail, UserList

urlpatterns = [
    path("", UserList.as_view(), name="list-create"),
    path("<int:pk>/", UserDetail.as_view(), name="get-update-delete"),
    path("profile/<int:pk>/", Profile.as_view(), name="get-update"),
    path("password/", Password.as_view(), name="update"),
    path("roles/", RoleList.as_view(), name="list-create"),
    path("roles/<int:pk>/", RoleDetail.as_view(), name="get-update-delete"),
]
