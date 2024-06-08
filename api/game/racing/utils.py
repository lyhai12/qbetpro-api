from datetime import datetime, timedelta
from random import randint
from time import sleep

from django_tenants.utils import schema_context, tenant_context
from game.models import Game, GameInstance, GameState
from game.racing.scrapper import get_game_detail, get_games
from shop.models import Shop
from tenants.models import Tenant


def create_game_instances(game_instance: GameInstance):
    tenants = Tenant.objects.filter().exclude(schema_name="public")
    game_name = game_instance.game.name
    for tenant in tenants:
        with tenant_context(tenant):
            game = Game.objects.get(name=game_name)
            g_states = GameState.objects.filter(is_active=True, game=game)
            for g_state in g_states:
                GameInstance.objects.create(
                    game=game,
                    game_number=game_instance.game_number,
                    status=game_instance.status,
                    result=game_instance.result,
                    shop=g_state.shop,
                    event_id=game_instance.event_id,
                    metadata=game_instance.metadata,
                    starts_at=game_instance.starts_at,
                    ends_at=game_instance.ends_at,
                    result_timestamp=game_instance.result_timestamp,
                )


def update_game_instances(game_instance: GameInstance, is_result_changed: bool = False):
    tenants = Tenant.objects.filter().exclude(schema_name="public")
    game_name = game_instance.game.name
    for tenant in tenants:
        with tenant_context(tenant):
            game = Game.objects.get(name=game_name)
            game_instances = GameInstance.objects.filter(
                game=game, event_id=game_instance.event_id
            )
            game_instances.update(
                game=game,
                game_number=game_instance.game_number,
                status=game_instance.status,
                result=game_instance.result,
                metadata=game_instance.metadata,
                starts_at=game_instance.starts_at,
                ends_at=game_instance.ends_at,
                result_timestamp=game_instance.result_timestamp,
            )
            if is_result_changed and game_instance.status == "CLOSED":
                # run bets win update
                pass


def get_datetime(text: str, offset_hrs: int = 3) -> datetime:
    date = datetime.strptime(text, "%Y/%m/%d %H:%M:%S")
    server_date = date - timedelta(hours=3)
    return server_date


def filter_open_games(games: list, event_id: str = None) -> list:
    open_games = []
    now = datetime.now()
    for g in games:
        # filter games that have not started yet
        if event_id is None:
            if get_datetime(g["StartDateTimeAsWords"]) > now:
                open_games.append(g)
        else:
            if (
                g["EventId"] > event_id
                and get_datetime(g["StartDateTimeAsWords"]) > now
            ):
                open_games.append(g)
    return open_games


def parse_game(
    game_data: dict,
) -> dict:
    data = {
        "game_number": game_data["Number"],
        "event_id": game_data["EventId"],
        "starts_at": get_datetime(game_data["StartDateTimeAsWords"]),
        "ends_at": get_datetime(game_data["StartDateTimeAsWords"])
        + timedelta(minutes=1),
        "metadata": {
            "Race": game_data["Race"],
            "PrimaryMarkets": game_data["PrimaryMarkets"],
        },
    }
    return data


def get_racing_games(game_name: str) -> None:
    # get games
    res = get_games(game_name)
    games = res["Data"]
    public_game_instances = []
    with schema_context("public"):
        game = Game.objects.get(name=game_name)
        public_shop = Shop.objects.get(name="public")
        last_game_instance = GameInstance.objects.filter(game=game).order_by(
            "-event_id"
        )[:1]
        if not last_game_instance:
            open_games = filter_open_games(games)
        else:
            event_id = last_game_instance[0].event_id
            open_games = filter_open_games(games, event_id)
        games_detail = []
        for o_game in open_games:
            sleep(randint(2, 4))
            # sleep for random sec
            game_detail = get_game_detail(
                event_id=o_game["EventId"], game_name=game_name
            )
            games_detail.append(parse_game(game_detail["Event"]))
        # create public game instances
        for game_detail in games_detail:
            g_instance = GameInstance.objects.create(
                **game_detail, game=game, shop=public_shop, status="CLOSED"
            )
            public_game_instances.append(g_instance)
    # create game instances
    for g_instance in public_game_instances:
        create_game_instances(g_instance)
