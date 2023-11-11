from rest_framework import generics

from .models import Bet, BetItem
from .serializers import BetItemSerializer, BetSerializer


class BetItemList(generics.ListCreateAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = BetItemSerializer


class BetItemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = BetItemSerializer


class BetList(generics.ListCreateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer


class BetDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer
