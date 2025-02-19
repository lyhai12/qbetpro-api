from auths.modules import Modules
from auths.permissions import IsAuthorized, IsShopUser
from django.db.models import Prefetch, Sum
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


class BetFilter(filters.FilterSet):
    query = filters.CharFilter(field_name="name", lookup_expr="icontains")
    game_number = filters.NumberFilter(
        field_name="bet_items__game__game_number", lookup_expr="exact"
    )
    status = filters.CharFilter(method="status_filter")
    win = filters.NumberFilter(method="win_filter")

    class Meta:
        model = Bet
        fields = ["shop", "id"]

    def status_filter(self, queryset, name, value):
        if value == "unclaimed":
            return queryset.filter(status="PENDING").filter(bet_items__win__gte=1)
        return queryset.filter(status__icontains=value)

    def win_filter(self, queryset, name, value):
        return queryset.annotate(win_sum=Sum("bet_items__win")).filter(
            win_sum__gte=value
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
    prefetch_bet_items = Prefetch(
        "bet_items", BetItem.objects.select_related("game__game")
    )
    queryset = (
        Bet.objects.all()
        .select_related("owner__role")
        .select_related("owner__shop")
        .prefetch_related(prefetch_bet_items)
        .order_by("-id")
    )
    serializer_class = BetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = BetFilter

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
