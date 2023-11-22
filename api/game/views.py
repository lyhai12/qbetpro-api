import datetime

from auths.models import Modules
from auths.permissions import IsAuthorized
from common.utils import parse_result
from rest_framework import generics
from rest_framework.response import Response

from .models import Game, GameInstance
from .serializers import GameInstanceSerializer, GameSerializer


class GameList(generics.ListCreateAPIView):
    queryset = Game.objects.all().order_by("-id")
    serializer_class = GameSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class GameDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Game.objects.all().order_by("-id")
    serializer_class = GameSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class GameInstanceList(generics.ListCreateAPIView):
    queryset = GameInstance.objects.all().order_by("-id")
    serializer_class = GameInstanceSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]

    def get(self, request, *args, **kwargs):
        params = request.query_params
        game_number = params.get("gameNumber", None)
        if game_number != None:
            self.queryset = self.queryset.filter(game_number=int(game_number))
        return super().get(request, *args, **kwargs)


class GameInstanceDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = GameInstance.objects.all().order_by("-id")
    serializer_class = GameInstanceSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class OpenGame(generics.RetrieveAPIView):
    serializer_class = GameSerializer

    def get(self, request, *args, **kwargs):
        keno = Game.objects.get(name="keno")
        # get last keno game of today
        today = datetime.datetime.now(datetime.timezone.utc)
        start_date = datetime.datetime(
            year=today.year,
            month=today.month,
            day=today.day,
            hour=0,
            minute=0,
            second=0,
        )
        last_games = GameInstance.objects.filter(
            game=keno, created_at__gt=start_date, status="CLOSED"
        ).order_by("-created_at")[:10]
        open = GameInstance.objects.filter(status="OPEN").order_by("-created_at")[:1]
        if not open:
            # if no open game found
            return Response(data={}, status=400)
        open = open[0]
        last_game_res = []
        last_game_no = 0
        if len(last_games) > 0:
            last_game_res = parse_result(last_games[0].result)
            last_game_no = last_games[0].game_number

        data = {
            "game": {
                "gameNumber": open.game_number,
            },
            "openGame": {
                "id": open.id,
                "gameNumber": open.game_number,
            },
            "lastGame": {"gameNumber": last_game_no},
            "recent": [
                {
                    "gameNumber": last_game.game_number,
                    "results": parse_result(last_game.result),
                }
                for last_game in last_games
            ],
            "result": last_game_res,
        }

        return Response(data=data, status=200)


class GameResult(generics.RetrieveAPIView):
    serializer_class = GameSerializer

    def get(self, request, *args, **kwargs):
        game_number = request.GET.get("gameNumber")
        today = datetime.datetime.now(datetime.timezone.utc)
        start_date = datetime.datetime(
            year=today.year,
            month=today.month,
            day=today.day,
            hour=0,
            minute=0,
            second=0,
        )

        keno = Game.objects.get(name="keno")
        game = GameInstance.objects.filter(
            game=keno, created_at__gt=start_date, game_number=game_number
        ).order_by("-created_at")[:1]
        if not game:
            # game not found
            return Response(data={}, status=400)
        game = game[0]
        if game.status != "CLOSED":
            # game result not available yet
            return Response(data={}, status=400)
        open = GameInstance.objects.filter(status="OPEN").order_by("-created_at")[:1]
        if not open:
            # if no open game found
            return Response(data={}, status=400)
        open = open[0]
        # get last keno game of today
        last_games = GameInstance.objects.filter(
            game=keno, created_at__gt=start_date, status="CLOSED"
        ).order_by("-created_at")[:10]

        data = {
            "game": {
                "gameNumber": game.game_number,
            },
            "openGame": {
                "id": open.id,
                "gameNumber": open.game_number,
            },
            "recent": [
                {
                    "gameNumber": last_game.game_number,
                    "results": parse_result(last_game.result),
                }
                for last_game in last_games
            ],
            "result": parse_result(game.result),
        }

        return Response(data=data, status=200)
