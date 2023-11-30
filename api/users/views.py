from auths.modules import Modules
from auths.permissions import IsAuthorized
from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.response import Response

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
    permission_classes = [IsAuthorized.with_module(Modules.ROLE.value)]

    def delete(self, request, *args, **kwargs):
        role = Role.objects.get(pk=kwargs.get("pk"))
        if role.is_immutable:
            return Response(
                {"non_field_errors": ["System roles can't be deleted."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().delete(request, *args, **kwargs)
