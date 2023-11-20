from auths.models import Modules
from auths.permissions import IsAuthorized
from django.contrib.auth import get_user_model
from rest_framework import generics

from .models import Role
from .serializers import RoleSerializer, UserSerializer


class UserList(generics.ListCreateAPIView):
    queryset = get_user_model().objects.all().order_by("-id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthorized.with_module(Modules.USER.value)]


class UserDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = get_user_model().objects.all().order_by("-id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthorized.with_module(Modules.USER.value)]


class RoleList(generics.ListCreateAPIView):
    queryset = Role.objects.all().order_by("-id")
    serializer_class = RoleSerializer
    permission_classes = [IsAuthorized.with_module(Modules.ROLE.value)]


class RoleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Role.objects.all().order_by("-id")
    serializer_class = RoleSerializer
    permission_classes = [IsAuthorized.with_module(Modules.Role.value)]
