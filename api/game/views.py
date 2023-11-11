from rest_framework import generics

from .models import Game, GameInstance
from .serializers import GameInstanceSerializer, GameSerializer


class GameList(generics.ListCreateAPIView):
    queryset = Game.objects.all().order_by("-id")
    serializer_class = GameSerializer


class GameDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Game.objects.all().order_by("-id")
    serializer_class = GameSerializer


class GameInstanceList(generics.ListCreateAPIView):
    queryset = GameInstance.objects.all().order_by("-id")
    serializer_class = GameInstanceSerializer


class GameInstanceDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = GameInstance.objects.all().order_by("-id")
    serializer_class = GameInstanceSerializer
