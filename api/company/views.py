from auths.models import Modules
from auths.permissions import IsAuthorized
from rest_framework import generics

from .models import Company
from .serializers import CompanySerializer


class CompanyList(generics.ListCreateAPIView):
    queryset = Company.objects.all().order_by("-id")
    serializer_class = CompanySerializer
    permission_classes = [IsAuthorized.with_module(Modules.COMPANY.value)]


class CompanyDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Company.objects.all().order_by("-id")
    serializer_class = CompanySerializer
    permission_classes = [IsAuthorized.with_module(Modules.COMPANY.value)]
