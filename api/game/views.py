import datetime

from auths.modules import Modules
from auths.permissions import IsAuthorized
from django.conf import settings
from game import game_constants
from game.utils import parse_result
from rest_framework import generics
from rest_framework.response import Response

from .models import Game, GameInstance
from .serializers import GameInstanceSerializer, GameSerializer


class GameList(generics.ListCreateAPIView):
    queryset = Game.objects.all().order_by("-id")
    serializer_class = GameSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class GameDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Game.objects.all()
    serializer_class = GameSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class GameInstanceList(generics.ListCreateAPIView):
    queryset = GameInstance.objects.all().order_by("-id")
    serializer_class = GameInstanceSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(shop=user.shop)
        date_format = settings.DATE_FORMAT
        params = self.request.query_params
        game_number = params.get("gameNumber", None)
        start = params.get("from", None)
        end = params.get("to", None)
        if game_number is not None:
            self.queryset = self.queryset.filter(game_number=int(game_number))
        if start is not None and end is not None:
            start = datetime.datetime.strptime(params["from"], date_format).date()
            end = datetime.datetime.strptime(params["to"], date_format).date()
            self.queryset = self.queryset.filter(
                created_at__lte=end, created_at__gte=start
            )
        return super().get_queryset()


class GameInstanceDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = GameInstance.objects.all()
    serializer_class = GameInstanceSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(shop=user.shop)
        return super().get_queryset()


class OpenGame(generics.RetrieveAPIView):
    serializer_class = GameSerializer

    def get(self, request, shop_name, *args, **kwargs):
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

        last_games = (
            GameInstance.objects.filter(shop__name=shop_name)
            .filter(game=keno, created_at__gt=start_date, status="CLOSED")
            .order_by("-created_at")[:5]
        )
        open = (
            GameInstance.objects.filter(shop__name=shop_name)
            .filter(status="OPEN")
            .order_by("-created_at")[:1]
        )
        if not open:
            # if no open game found
            return Response(data={}, status=400)
        open = open[0]
        last_game_res = []
        last_game_no = game_constants.KENO_INIT_NUMBER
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
                "createdAt": f"{open.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",
                "cdm": game_constants.KENO_CDM,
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

    def get(self, request, shop_name, *args, **kwargs):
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
        game = (
            GameInstance.objects.filter(shop__name=shop_name)
            .filter(game=keno, created_at__gt=start_date, game_number=game_number)
            .order_by("-created_at")[:1]
        )
        if not game:
            # game not found
            return Response(data={}, status=400)
        game = game[0]
        if game.status != "CLOSED":
            # game result not available yet
            return Response(data={}, status=400)
        # get last keno game of today
        last_games = (
            GameInstance.objects.filter(shop__name=shop_name)
            .filter(game=keno, created_at__gt=start_date, status="CLOSED")
            .order_by("-created_at")[:5]
        )

        # get open game
        open = (
            GameInstance.objects.filter(shop__name=shop_name)
            .filter(status="OPEN")
            .order_by("-created_at")[:1]
        )
        if not open:
            # if no open game found
            open_game = {}
        else:
            open = open[0]
            open_game = {
                "id": open.id,
                "gameNumber": open.game_number,
                "createdAt": f"{open.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",
                "cdm": game_constants.KENO_CDM,
            }

        data = {
            "game": {
                "gameNumber": game.game_number,
            },
            "openGame": open_game,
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
