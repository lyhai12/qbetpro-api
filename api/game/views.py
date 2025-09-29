import datetime

from auths.modules import Modules
from auths.permissions import IsAuthenticated, IsAuthorized
from common.constants import GAME_MODES
from common.utils import get_start_end_dates
from django_filters import rest_framework as filters
from game import game_constants
from game.utils import parse_result
from rest_framework import generics, status
from rest_framework.response import Response

from .models import Game, GameInstance, GameRule, GameState
from .serializers import (
    GameInstanceSerializer,
    GameRuleSerializer,
    GameSerializer,
    GameStateSerializer,
)


class GameFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Game
        fields: list[str] = []


class GameList(generics.ListCreateAPIView):
    queryset = Game.objects.all().order_by("-id")
    serializer_class = GameSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = GameFilter


class GameDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Game.objects.all()
    serializer_class = GameSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class GameInstanceFilter(filters.FilterSet):
    class Meta:
        model = GameInstance
        fields = ["status"]


class GameInstanceList(generics.ListCreateAPIView):
    queryset = GameInstance.objects.all().order_by("-id")
    serializer_class = GameInstanceSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = GameInstanceFilter

    def get_queryset(self):
        user = self.request.user
        if user.shop is not None:
            self.queryset = self.queryset.filter(shop=user.shop)
        params = self.request.query_params
        game_number = params.get("gameNumber", None)
        start = params.get("from", None)
        end = params.get("to", None)
        if game_number is not None:
            self.queryset = self.queryset.filter(game_number=int(game_number))
        if start is not None and end is not None:
            start, end = get_start_end_dates(params=params)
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


class GameRuleFilter(filters.FilterSet):
    game_name = filters.CharFilter(field_name="game__name", lookup_expr="icontains")

    class Meta:
        model = GameRule
        fields: list[str] = []


class GameRuleList(generics.ListCreateAPIView):
    queryset = GameRule.objects.all().order_by("-id")
    serializer_class = GameRuleSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = GameRuleFilter


class GameRuleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = GameRule.objects.all()
    serializer_class = GameRuleSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class GameStateFilter(filters.FilterSet):
    shop_id = filters.CharFilter(field_name="shop__id", lookup_expr="exact")

    class Meta:
        model = GameState
        fields: list[str] = []


class GameStateList(generics.ListCreateAPIView):
    queryset = GameState.objects.all().order_by("-id")
    serializer_class = GameStateSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = GameStateFilter


class GameStateDetail(generics.RetrieveUpdateAPIView):
    queryset = GameState.objects.all()
    serializer_class = GameStateSerializer
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]


class OpenGame(generics.RetrieveAPIView):
    def get_keno_resp(self, shop_name: str, game_name: str):
        game = Game.objects.get(name=game_name)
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

        keno_qs = GameInstance.objects.filter(
            shop__name=shop_name, game=game, created_at__gt=start_date
        )
        last_games = keno_qs.filter(status="CLOSED").order_by("-created_at")[:5]
        open_games = keno_qs.filter(status="OPEN").order_by("-created_at")[:1]

        if not open_games:
            # if no open game found
            return Response(data={}, status=400)
        open_game = open_games[0]
        last_game_res = []
        last_game_no = game.init_number
        if len(last_games) > 0:
            last_game_res = parse_result(last_games[0].result)
            last_game_no = last_games[0].game_number

        game_states = GameState.objects.filter(
            game=game, shop__name=shop_name
        ).select_related("game_rule")[:1]
        game_rule = game_states[0].game_rule.rule

        data = {
            "gameRule": game_rule,
            "game": {
                "gameNumber": open_game.game_number,
            },
            "openGame": {
                "id": open_game.id,
                "gameNumber": open_game.game_number,
                "createdAt": f"{open_game.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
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

    def get(self, request, shop_name, game_name, *args, **kwargs):
        if game_name == "keno" or game_name == "redkeno":
            return self.get_keno_resp(shop_name=shop_name, game_name=game_name)
        elif game_name == "spin":
            game = Game.objects.get(name=game_name)
            # get last game of today
            today = datetime.datetime.now(datetime.timezone.utc)
            start_date = datetime.datetime(
                year=today.year,
                month=today.month,
                day=today.day,
                hour=0,
                minute=0,
                second=0,
            )

            game_qs = GameInstance.objects.filter(
                shop__name=shop_name, game=game, created_at__gt=start_date
            )
            last_games = game_qs.filter(status="CLOSED").order_by("-created_at")[:100]
            open_games = game_qs.filter(status="OPEN").order_by("-created_at")[:1]

            if not open_games:
                # if no open game found
                return Response(data={}, status=400)
            open_game = open_games[0]

            game_states = GameState.objects.filter(game=game, shop__name=shop_name)[:1]
            game_rule = game_states[0].game_rule.rule

            data = {
                "gameRule": game_rule,
                "openGame": {
                    "id": open_game.id,
                    "gameNumber": open_game.game_number,
                    "status": open_game.status,
                    "gameResult": (
                        int(open_game.result) if not open_game.result == "" else None
                    ),
                    "createdAt": f"{open_game.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
                    "cdm": game_constants.KENO_CDM,
                },
                "recent": [
                    {
                        "id": last_game.id,
                        "gameNumber": last_game.game_number,
                        "status": last_game.status,
                        "gameResult": (
                            int(last_game.result)
                            if not last_game.result == ""
                            else None
                        ),
                        "createdAt": f"{last_game.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
                        "cdm": game_constants.KENO_CDM,
                    }
                    for last_game in last_games
                ],
            }
            return Response(data=data, status=200)
        return Response(data={}, status=404)


class GameResult(generics.RetrieveAPIView):
    def get_keno_result_resp(self, request, shop_name: str, game_name: str):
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

        game = Game.objects.get(name=game_name)
        game_qs = (
            GameInstance.objects.filter(shop__name=shop_name)
            .filter(game=game, created_at__gt=start_date, game_number=game_number)
            .order_by("-created_at")[:1]
        )
        if not game_qs:
            # game not found
            return Response(data={}, status=400)
        game_instance = game_qs[0]
        if game_instance.status != "CLOSED":
            # game result not available yet
            return Response(data={}, status=400)

        # get open and last keno games of today
        keno_qs = GameInstance.objects.filter(
            shop__name=shop_name, game=game, created_at__gt=start_date
        )
        last_games = keno_qs.filter(status="CLOSED").order_by("-created_at")[:5]
        open_games = keno_qs.filter(status="OPEN").order_by("-created_at")[:1]

        game_states = GameState.objects.filter(
            game=game, shop__name=shop_name
        ).select_related("game_rule")[:1]
        game_rule = game_states[0].game_rule.rule
        if not open_games:
            # if no open game found
            open_game = {}
        else:
            open_g = open_games[0]
            open_game = {
                "id": open_g.id,
                "gameNumber": open_g.game_number,
                "createdAt": f"{open_g.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",
                "cdm": game_constants.KENO_CDM,
            }

        data = {
            "gameRule": game_rule,
            "game": {
                "gameNumber": game_instance.game_number,
            },
            "openGame": open_game,
            "recent": [
                {
                    "gameNumber": last_game.game_number,
                    "results": parse_result(last_game.result),
                }
                for last_game in last_games
            ],
            "result": parse_result(game_instance.result),
        }
        return Response(data=data, status=200)

    def get(self, request, shop_name, game_name, *args, **kwargs):
        if game_name == "keno" or game_name == "redkeno":
            return self.get_keno_result_resp(
                request, shop_name=shop_name, game_name=game_name
            )
        elif game_name == "spin":
            game_number = request.GET.get("gameNumber")
            game = Game.objects.get(name=game_name)
            today = datetime.datetime.now(datetime.timezone.utc)
            start_date = datetime.datetime(
                year=today.year,
                month=today.month,
                day=today.day,
                hour=0,
                minute=0,
                second=0,
            )

            game_qs = (
                GameInstance.objects.filter(shop__name=shop_name)
                .filter(game=game, created_at__gt=start_date, game_number=game_number)
                .order_by("-created_at")[:1]
            )
            if not game_qs:
                # game not found
                return Response(data={}, status=400)
            gameFound = game_qs[0]
            if gameFound.status != "CLOSED":
                # game result not available yet
                return Response(data={}, status=400)

            # get open and last keno games of today
            ol_game_qs = GameInstance.objects.filter(
                shop__name=shop_name, game=game, created_at__gt=start_date
            )
            open_games = ol_game_qs.filter(status="OPEN").order_by("-created_at")[:1]
            if not open_games:
                open_game = {}
            else:
                open_g = open_games[0]
                open_game = {
                    "id": open_g.id,
                    "gameNumber": open_g.game_number,
                    "status": open_g.status,
                    "gameResult": (
                        int(open_g.result) if not open_g.result == "" else None
                    ),
                    "createdAt": f"{open_g.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
                    "cdm": game_constants.KENO_CDM,
                }

            game_states = GameState.objects.filter(game=game, shop__name=shop_name)[:1]
            game_rule = game_states[0].game_rule.rule

            last_games = ol_game_qs.filter(status="CLOSED").order_by("-created_at")[
                :100
            ]

            data = {
                "gameRule": game_rule,
                "result": {
                    "id": gameFound.id,
                    "gameNumber": gameFound.game_number,
                    "status": gameFound.status,
                    "gameResult": (
                        int(gameFound.result) if not gameFound.result == "" else None
                    ),
                    "createdAt": f"{gameFound.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
                    "cdm": game_constants.KENO_CDM,
                },
                "openGame": open_game,
                "recent": [
                    {
                        "id": last_game.id,
                        "gameNumber": last_game.game_number,
                        "status": last_game.status,
                        "gameResult": (
                            int(last_game.result)
                            if not last_game.result == ""
                            else None
                        ),
                        "createdAt": f"{last_game.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
                        "cdm": game_constants.KENO_CDM,
                    }
                    for last_game in last_games
                ],
            }

            return Response(data=data, status=200)
        return Response(data={}, status=404)


class RecentGame(generics.RetrieveAPIView):
    def get(self, request, shop_name, game_name, *args, **kwargs):
        if game_name == "keno":
            return Response(data={}, status=400)
        elif game_name == "spin":
            game = Game.objects.get(name=game_name)
            # get last game of today
            today = datetime.datetime.now(datetime.timezone.utc)
            start_date = datetime.datetime(
                year=today.year,
                month=today.month,
                day=today.day,
                hour=0,
                minute=0,
                second=0,
            )

            game_qs = GameInstance.objects.filter(
                shop__name=shop_name, game=game, created_at__gt=start_date
            )
            last_games = game_qs.filter(status="CLOSED").order_by("-created_at")[:100]

            data = [
                {
                    "id": last_game.id,
                    "gameNumber": last_game.game_number,
                    "status": last_game.status,
                    "gameResult": (
                        int(last_game.result) if not last_game.result == "" else None
                    ),
                    "createdAt": f"{last_game.created_at.strftime('%Y-%m-%dT%H:%M:%S')}+00:00",  # noqa
                    "cdm": game_constants.KENO_CDM,
                }
                for last_game in last_games
            ]
            return Response(data=data, status=200)
        return Response(data={}, status=404)


class GameModeList(generics.RetrieveAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.GAME.value)]

    def get(self, *args, **kwargs):
        data = GAME_MODES
        return Response(data=data, status=status.HTTP_200_OK)


class ShopGameList(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        shop_games = []
        # if user has no shop assigned to it return empty list
        user = request.user
        if user.shop is None:
            return Response(data=shop_games, status=status.HTTP_200_OK)
        # get all game states that for a shop
        g_states = GameState.objects.filter(
            shop=user.shop, is_active=True
        ).select_related("game")
        shop_games = [g_state.game.name for g_state in g_states]
        return Response(data=shop_games, status=status.HTTP_200_OK)
