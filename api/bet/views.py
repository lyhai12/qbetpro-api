from auths.modules import Modules
from auths.permissions import IsAuthorized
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
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]


class BetItemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = BetItemSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]


class BetList(generics.ListCreateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]


class BetDetail(generics.RetrieveAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]


class CancelBet(generics.UpdateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = CancelBetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]


class RedeemBet(generics.UpdateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = RedeemBetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]
