from rest_framework import generics

from .models import Shop
from .serializers import ShopSerializer


class ShopList(generics.ListCreateAPIView):
    queryset = Shop.objects.all().order_by("-id")
    serializer_class = ShopSerializer


class ShopDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Shop.objects.all().order_by("-id")
    serializer_class = ShopSerializer
