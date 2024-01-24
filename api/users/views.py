import coreapi
from auths.modules import Modules
from auths.permissions import IsAuthenticated, IsAuthorized, IsOwnSelve
from django.contrib.auth import get_user_model
from rest_framework import generics, serializers, status
from rest_framework.filters import BaseFilterBackend
from rest_framework.response import Response

from .models import Role
from .serializers import PasswordSerializer, RoleSerializer, UserSerializer

User = get_user_model()


class RoleFilterBackend(BaseFilterBackend):
    def get_schema_fields(self, view):
        return [
            coreapi.Field(name="query", location="query", required=False, type="string")
        ]

    def filter_queryset(self, request, queryset, view):
        params = request.query_params
        if "query" in params:
            query = params["query"]
            return queryset.filter(name__icontains=query)
        return queryset


class UserFilterBackend(BaseFilterBackend):
    def get_schema_fields(self, view):
        return [
            coreapi.Field(name="shop", location="query", required=False, type="string")
        ]

    def filter_queryset(self, request, queryset, view):
        params = request.query_params
        if "shop" in params:
            shop = params["shop"]
            return queryset.filter(shop__id=shop)
        return queryset


class UserList(generics.ListCreateAPIView):
    filter_backends = [UserFilterBackend]
    queryset = User.objects.all().order_by("-id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthorized.with_module(Modules.USER.value)]

    def get_queryset(self):
        # filter users by logged in user role type
        user = self.request.user
        # if it's cashier only show return it self
        if user.role.name == "cashier":
            self.queryset = self.queryset.filter(id=user.id)
        elif user.role.name == "supervisor":
            self.queryset = self.queryset.filter(shop=user.shop)
        return super().get_queryset()


class UserDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthorized.with_module(Modules.USER.value)]


class Profile(generics.RetrieveUpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsOwnSelve]


class Password(generics.UpdateAPIView):
    serializer_class = PasswordSerializer
    permission_classes = [IsAuthenticated]

    def update_password(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        user = request.user
        if serializer.is_valid(raise_exception=True):
            new_password = serializer.validated_data["new_password"]
            current_password = serializer.validated_data["current_password"]
            if not user.check_password(current_password):
                raise serializers.ValidationError(
                    {"current_password": ["Wrong current password."]}
                )
            user.set_password(new_password)
            user.password_changed = False
            user.save()
            return Response(
                {
                    "message": "Password updated.",
                },
                status=status.HTTP_200_OK,
            )
        return Response(
            {
                "non_field_errors": [
                    "Something went wrong while updating your password."
                ]
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    def put(self, request, *args, **kwargs):
        return self.update_password(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.update_password(request, *args, **kwargs)


class RoleList(generics.ListCreateAPIView):
    filter_backends = [RoleFilterBackend]
    queryset = Role.objects.all().order_by("-id")
    serializer_class = RoleSerializer
    permission_classes = [IsAuthorized.with_module(Modules.ROLE.value)]


class RoleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Role.objects.all()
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
