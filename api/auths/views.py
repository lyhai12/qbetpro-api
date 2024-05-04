from django.contrib.auth import logout
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
from django_filters import rest_framework as filters
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from shop.serializers import ShopSerializer
from users.serializers import UserSerializer

from .models import Permission, Token
from .modules import AdminModules, Modules
from .permissions import IsAuthorized
from .serializers import (
    AuthTokenObtainPairSerializer,
    LoginSerializer,
    ModuleSerializer,
    PermissionSerializer,
)
from .utils import blacklist_user_tokens


def get_tokens_for_user(user, tenant):
    refresh = AuthTokenObtainPairSerializer.get_token(user, tenant)

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


class Login(generics.CreateAPIView):
    serializer_class = LoginSerializer

    @csrf_exempt
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid(raise_exception=True):
            tenant = request.tenant
            user = serializer.validated_data["user"]
            # blacklist existing user refresh_tokens first
            blacklist_user_tokens(user=user)
            tokens = get_tokens_for_user(user, request.tenant)
            permissions = []
            perms = Permission.objects.filter(role=user.role)
            for p in perms:
                access = []
                if p.read:
                    access.append("read")
                if p.create:
                    access.append("create")
                if p.update:
                    access.append("update")
                if p.delete:
                    access.append("delete")
                permissions.append({"module_type": p.module, "permissions": access})
            return Response(
                {
                    "tokens": tokens,
                    "user": UserSerializer(user).data,
                    "tenant": tenant.schema_name,
                    "shop": ShopSerializer(user.shop).data,
                    "permissions": permissions,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"non_field_errors": ["Invalid credentials."]},
            status=status.HTTP_401_UNAUTHORIZED,
        )


class Logout(APIView):
    def post(self, request, format=None):
        """
        Logout - doc please XXX
        """
        Token.objects.filter(user=request.user.id).delete()
        logout(request)
        return Response({"success": "Logout Successful"}, status=status.HTTP_200_OK)


class PermissionFilter(filters.FilterSet):
    role = filters.CharFilter(field_name="role__name", lookup_expr="icontains")

    class Meta:
        model = Permission
        fields = []


class PermissionList(generics.ListCreateAPIView):
    queryset = Permission.objects.all().order_by("-id")
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthorized.with_module(Modules.PERMISSION.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = PermissionFilter


class PermissionDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Permission.objects.all().order_by("-id")
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthorized.with_module(Modules.PERMISSION.value)]

    def delete(self, request, *args, **kwargs):
        permission = Permission.objects.get(pk=kwargs.get("pk"))
        if permission.is_immutable:
            return Response(
                {"non_field_errors": ["System permissions can't be deleted."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().delete(request, *args, **kwargs)

    def perform_destroy(self, instance):
        # because delete method is overriden by delete property
        with connection.cursor() as cursor:
            cursor.execute(f"DELETE FROM auths_permission WHERE id={instance.id}")


class ModulesList(generics.RetrieveAPIView):
    serializer_class = ModuleSerializer

    def get(self, request, *args, **kwargs):
        modules = Modules
        if request.tenant.schema_name == "public":
            modules = AdminModules
        data = [item.value for item in modules]
        return Response(data=data, status=status.HTTP_200_OK)
