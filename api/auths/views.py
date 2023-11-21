from django.contrib.auth import logout
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from shop.serializers import ShopSerializer
from users.serializers import UserSerializer

from .models import Permission, Token
from .modules import Modules
from .permissions import IsAuthorized
from .serializers import LoginSerializer, PermissionSerializer


class Login(generics.CreateAPIView):
    serializer_class = LoginSerializer

    @csrf_exempt
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.validated_data["user"]
            user = serializer.validated_data["user"]
            token, created = Token.objects.get_or_create(user=user)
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
                    "token": token.key,
                    "user": UserSerializer(user).data,
                    "shop": ShopSerializer(user.shop).data,
                    "permissions": permissions,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"error": "Invalid Credentials"},
            status=status.HTTP_401_UNAUTHORIZED,  # noqa
        )


class Logout(APIView):
    def post(self, request, format=None):
        """
        Logout - doc please XXX
        """
        Token.objects.filter(user=request.user.id).delete()
        logout(request)
        return Response({"success": "Logout Successful"}, status=status.HTTP_200_OK)


class PermissionList(generics.ListCreateAPIView):
    queryset = Permission.objects.all().order_by("-id")
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthorized.with_module(Modules.PERMISSION.value)]


class PermissionDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Permission.objects.all().order_by("-id")
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthorized.with_module(Modules.PERMISSION.value)]


class ModulesList(generics.RetrieveAPIView):
    def get(self, request, *args, **kwargs):
        data = [item.value for item in Modules]
        return Response(data=data, status=status.HTTP_200_OK)
