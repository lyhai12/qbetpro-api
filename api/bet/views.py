from rest_framework import generics

from .models import Bet, BetItem
from .serializers import (
    BetItemSerializer,
    BetSerializer,
    CancelBetSerializer,
    RedeemBetSerializer,
)


class BetItemList(generics.ListCreateAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = BetItemSerializer


class BetItemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = BetItemSerializer


class BetList(generics.ListCreateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer


class BetDetail(generics.RetrieveAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer


class CancelBet(generics.UpdateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = CancelBetSerializer


class RedeemBet(generics.UpdateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = RedeemBetSerializer
