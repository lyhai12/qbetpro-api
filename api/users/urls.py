from django.urls import path

from .views import (Password, Profile, RoleDetail, RoleList, UserDetail,
                    UserList)

urlpatterns = [
    path("", UserList.as_view(), name="user-list-create"),
    path("<int:pk>/", UserDetail.as_view(), name="user-detail"),
    path("profile/<int:pk>/", Profile.as_view(), name="profile-get-update"),
    path("password/", Password.as_view(), name="password-update"),
    path("roles/", RoleList.as_view(), name="role-list-create"),
    path("roles/<int:pk>/", RoleDetail.as_view(), name="role-detail"),
]
