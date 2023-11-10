from django.urls import path
from rest_framework import routers

from .views import Login, Logout

router = routers.DefaultRouter()

urlpatterns = [
    path("login/", Login.as_view(), name="login"),
    path("logout/", Logout.as_view(), name="logout"),
]

urlpatterns = urlpatterns + router.urls
