from auths.modules import AdminModules
from auths.permissions import IsAuthorized
from rest_framework import generics

from .models import Tenant
from .serializers import TenantSerializer


class TenantList(generics.ListCreateAPIView):
    queryset = Tenant.objects.all().order_by("-id")
    serializer_class = TenantSerializer
    permission_classes = [IsAuthorized.with_module(AdminModules.TENANT.value)]


class TenantDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Tenant.objects.all().order_by("-id")
    serializer_class = TenantSerializer
    permission_classes = [IsAuthorized.with_module(AdminModules.TENANT.value)]
