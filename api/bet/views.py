from rest_framework import generics

from .models import Bet
from .serializers import BetSerializer


class BetList(generics.ListCreateAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer


class BetDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Bet.objects.all().order_by("-id")
    serializer_class = BetSerializer
