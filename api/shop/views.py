from datetime import timedelta

from auths.modules import Modules
from auths.permissions import IsAuthorized
from bet.models import Bet
from common.utils import get_start_end_dates
from dashboard.utils import (
    get_daily_profit_stake,
    get_hourly_profit_stake,
    get_monthly_profit_stake,
    get_profit_and_stake,
    get_top_bet_stakes,
    get_top_bet_wins,
)
from django.utils import timezone
from django_filters import rest_framework as filters
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.serializers import ValidationError
from users.models import User

from .models import Jackpot, Shop
from .serializers import (
    JackpotSerializer,
    RecallBetSerializer,
    ReportSerializer,
    ShopSerializer,
    ShopWithSummarySerializer,
    SummarySerializer,
)
from .utils import report_cols


class ShopFilter(filters.FilterSet):
    query = filters.CharFilter(field_name="name", lookup_expr="icontains")
    agent_username = filters.CharFilter(
        field_name="agent__username", lookup_expr="icontains"
    )

    class Meta:
        model = Shop
        fields = ["is_active"]


class ShopList(generics.ListCreateAPIView):
    queryset = Shop.objects.all().order_by("-is_active").order_by("-id")
    serializer_class = ShopSerializer
    permission_classes = [IsAuthorized.with_module(Modules.SHOP.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = ShopFilter

    def get_serializer_class(self):
        params = self.request.query_params
        include_summary = params.get("include_summary", None)
        if include_summary is not None:
            return ShopWithSummarySerializer
        return self.serializer_class

    def get_queryset(self):
        user = self.request.user
        # get agent shops only for agent roles
        if user.role.name == "agent":
            self.queryset = self.queryset.filter(agent=user)
        return super().get_queryset()


class ShopDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Shop.objects.all()
    serializer_class = ShopSerializer
    permission_classes = [IsAuthorized.with_module(Modules.SHOP.value)]

    def get_queryset(self):
        user = self.request.user
        # get agent shops only for agent roles
        if user.role.name == "agent":
            self.queryset = self.queryset.filter(agent=user)
        return super().get_queryset()


class Summary(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = SummarySerializer
    permission_classes = [IsAuthorized.with_module(Modules.SHOP.value)]

    def get_queryset(self):
        request = self.request
        user = request.user
        # get only shop users
        self.queryset = self.queryset.filter(shop=user.shop)
        # if user role is cashier filter only that users queryset
        if user.role.name == "cashier":
            self.queryset = self.queryset.filter(id=user.id)
        return super().get_queryset()


class RecallBet(generics.ListAPIView):
    queryset = Bet.objects.all()
    serializer_class = RecallBetSerializer
    permission_classes = [IsAuthorized.with_module(Modules.BET.value)]

    def get_queryset(self):
        # filter all shop users or cashier only
        request = self.request
        user = request.user
        # get only shop users
        qs = super().get_queryset()
        self.queryset = qs.filter(shop=user.shop)
        # if user role is cashier filter only that users queryset
        if user.role.name == "cashier":
            self.queryset = self.queryset.filter(owner=user)
        # filter by username
        username = self.request.query_params.get("username", "")
        self.queryset = self.queryset.filter(owner__username__contains=username)
        # filter today bets
        start, end = get_start_end_dates(params={})
        self.queryset = self.queryset.filter(created_at__lte=end, created_at__gte=start)
        return self.queryset.order_by("-id")[:10]


class JackpotList(generics.ListCreateAPIView):
    queryset = Jackpot.objects.all().order_by("-id")
    serializer_class = JackpotSerializer
    permission_classes = [IsAuthorized.with_module(Modules.JACKPOT.value)]

    def get_queryset(self):
        # filter by shop id
        shop_id = self.request.parser_context.get("kwargs").get("shop")
        self.queryset = self.queryset.filter(shop=shop_id)
        return super().get_queryset()


class JackpotDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Jackpot.objects.all()
    serializer_class = JackpotSerializer
    permission_classes = [IsAuthorized.with_module(Modules.JACKPOT.value)]

    def get_queryset(self):
        # filter by shop id
        shop_id = self.request.parser_context.get("kwargs").get("shop")
        self.queryset = self.queryset.filter(shop=shop_id)
        return super().get_queryset()

    def perform_destroy(self, instance):
        if not instance.is_active:
            raise ValidationError(
                {"non_field_errors": ["Jackpot is not active anymore"]},
            )
        return super().perform_destroy(instance)


class ShopDashboard(generics.RetrieveAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.SHOP.value)]

    def get(self, request, shop, *args, **kwargs):
        profit_and_stake = get_profit_and_stake(shop=shop)
        daily_profit_stake = get_daily_profit_stake(shop=shop)
        monthly_profit_stake = get_monthly_profit_stake(shop=shop)
        top_bet_stakes = get_top_bet_stakes(shop_id=shop)
        top_bet_wins = get_top_bet_wins(shop_id=shop)
        # hourly
        y_from_time = timezone.now() - timedelta(days=1)
        y_from_time = y_from_time.replace(hour=3, minute=0, second=0, microsecond=0)
        y_to_time = y_from_time + timedelta(hours=15)
        t_from_time = y_from_time + timedelta(days=1)
        t_to_time = y_to_time + timedelta(days=1)
        hourly_profit_stake_yesterday = get_hourly_profit_stake(
            shop_id=shop, from_time=y_from_time, to_time=y_to_time
        )
        hourly_profit_stake_today = get_hourly_profit_stake(
            shop_id=shop, from_time=t_from_time, to_time=t_to_time
        )

        data = {
            "profit": profit_and_stake["profit"],
            "stake": profit_and_stake["stake"],
            "monthly": {
                "profit": monthly_profit_stake["balance"],
                "stake": monthly_profit_stake["stake"],
            },
            "daily": {
                "profit": daily_profit_stake["balance"],
                "stake": daily_profit_stake["stake"],
            },
            "top_stakes": {
                "this_month": top_bet_stakes["this_month"],
                "all_time": top_bet_stakes["all_time"],
            },
            "top_wins": {
                "this_month": top_bet_wins["this_month"],
                "all_time": top_bet_wins["all_time"],
            },
            "hourly_yesterday": {
                "win": hourly_profit_stake_yesterday["win"],
                "stake": hourly_profit_stake_yesterday["stake"],
            },
            "hourly_today": {
                "win": hourly_profit_stake_today["win"],
                "stake": hourly_profit_stake_today["stake"],
            },
        }
        return Response(
            data=data,
            status=status.HTTP_200_OK,
        )


class ReportFilter(filters.FilterSet):
    shop = filters.CharFilter(field_name="shop__name", lookup_expr="iexact")
    agent = filters.CharFilter(field_name="shop__agent__username", lookup_expr="iexact")

    class Meta:
        model = User
        fields = []


class ReportList(generics.ListAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.SHOP.value)]
    queryset = User.objects.all().exclude(shop=None).order_by("-shop__id")
    serializer_class = ReportSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = ReportFilter

    def get_queryset(self):
        # filter only agent shops for agent user
        user = self.request.user
        params = self.request.query_params
        game = params.get("game", None)
        # filter by date
        start, end = get_start_end_dates(params)
        if user.role.name == "agent":
            self.queryset = self.queryset.filter(shop__agent=user)
        filter_kwargs = {
            "bets__bet_items__created_at__lte": end,
            "bets__bet_items__created_at__gte": start,
        }
        if game is not None:
            filter_kwargs["bets__bet_items__game__game__name"] = game
        for col in report_cols:
            self.queryset = col["fn"](self.queryset, **filter_kwargs)
        return super().get_queryset()
