from auths.modules import Modules
from auths.permissions import IsAuthorized, IsShopUser
from django_filters import rest_framework as filters
from rest_framework import generics

from .models import Bet, BetItem
from .serializers import (
    BetItemReadSerializer,
    BetItemSerializer,
    BetReadSerializer,
    BetSerializer,
    CancelBetSerializer,
    RedeemBetSerializer,
)


class BetItemList(generics.ListCreateAPIView):
    queryset = BetItem.objects.all().order_by("-id")
    serializer_class = BetItemSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return BetItemReadSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(bet__shop=user.shop)

        return super().get_queryset()


class BetItemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = BetItem.objects.all()
    serializer_class = BetItemSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return BetItemReadSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(bet__shop=user.shop)

        return super().get_queryset()


class BetList(generics.ListCreateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_fields = ["shop"]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return BetReadSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(shop=user.shop)

        return super().get_queryset()


class BetDetail(generics.RetrieveAPIView):
    queryset = Bet.objects.all()
    serializer_class = BetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return BetReadSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(shop=user.shop)

        return super().get_queryset()


class CancelBet(generics.UpdateAPIView):
    queryset = Bet.objects.all()
    serializer_class = CancelBetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value), IsShopUser]

    def get_queryset(self):
        user = self.request.user
        self.queryset = self.queryset.filter(shop=user.shop)
        return super().get_queryset()


class RedeemBet(generics.UpdateAPIView):
    queryset = Bet.objects.all()
    serializer_class = RedeemBetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value), IsShopUser]

    def get_queryset(self):
        user = self.request.user
        self.queryset = self.queryset.filter(shop=user.shop)
        return super().get_queryset()
