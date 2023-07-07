from common.pagination import CustomPagination
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.response import Response
from tikvah_auth import permissions as MulugPermissions

from .serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    user_model = get_user_model()
    queryset = user_model.objects.all()
    permission_classes = [MulugPermissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_queryset(self):
        queryset = get_user_model().objects.all()
        if self.request.user.role in [
            "admin",
            "physician",
            "admin",
            "Admin",
            "customerservice",
        ]:
            return queryset
        else:
            queryset = queryset.filter(id=self.request.user.id)
        return queryset

    def get_permissions(self):
        if self.action == "list":
            permission_classes = [MulugPermissions.IsAdmin]
        elif self.action == "create":
            permission_classes = [MulugPermissions.IsAdmin]
        elif self.action == "retrieve":
            permission_classes = [
                MulugPermissions.IsAdmin | MulugPermissions.IsAuthenticated
            ]
        elif self.action == "partial_update":
            permission_classes = [
                MulugPermissions.IsAdmin | MulugPermissions.IsAuthenticated
            ]
        elif self.action == "destroy":
            permission_classes = [
                MulugPermissions.IsAdmin
                | MulugPermissions.IsCustomerService
                | MulugPermissions.IsAuthenticated
            ]
        else:
            permission_classes = [MulugPermissions.IsAdmin]
        return [permission() for permission in permission_classes]

    def update(self, request, *args, **kwargs):
        if not request.data.keys().isdisjoint(["password"]):
            new_password = request.data["password"]
            user = get_user_model().objects.get(pk=self.get_object().id)
            user.set_password(new_password)
            user.save()
            return Response({"detail": "Password Changed"}, status=status.HTTP_200_OK)
        else:
            return super().update(request, *args, **kwargs)

    def list(self, request):
        type = request.GET.get("type", None)
        user = get_user_model()
        paginator = CustomPagination()
        if type is not None:
            queryset = user.objects.filter(is_active=type)
        else:
            queryset = user.objects.all()
        qs = paginator.paginate_queryset(queryset, request)
        serializer = UserSerializer(qs, many=True)

        return paginator.get_paginated_response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = UserSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return Response({"User": serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, pk=None):
        queryset = self.get_queryset()
        user = get_object_or_404(queryset, pk=pk)
        serializer = UserSerializer(user)
        return Response(serializer.data)

    def destroy(self, request, pk=None):
        user = get_user_model().objects.filter(pk=pk).first()
        if (
            not request.user.role in ["admin", "customerservice"]
            and not request.user.id == user.id
        ):
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        else:
            user.delete()
            return Response(f"User {user.username} Deleted", status=status.HTTP_200_OK)
