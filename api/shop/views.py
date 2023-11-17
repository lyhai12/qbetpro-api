from bet.models import BetItem
from rest_framework import generics
from users.models import User

from .models import Shop
from .serializers import RecallBetSerializer, ShopSerializer, SummarySerializer


class ShopList(generics.ListCreateAPIView):
    queryset = Shop.objects.all().order_by("-id")
    serializer_class = ShopSerializer


class ShopDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Shop.objects.all().order_by("-id")
    serializer_class = ShopSerializer


class Summary(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = SummarySerializer


class RecallBet(generics.ListAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = RecallBetSerializer
