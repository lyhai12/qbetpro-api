from datetime import datetime, time, timedelta

from bet.models import Bet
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
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = RecallBetSerializer

    def get_queryset(self):
        # filter today bets
        today = datetime.now().date()
        tomorrow = today + timedelta(1)
        start = datetime.combine(today, time())
        end = datetime.combine(tomorrow, time())
        self.queryset = self.queryset.filter(created_at__lte=end, created_at__gte=start)
        return super().get_queryset()
