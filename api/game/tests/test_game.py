import pytest
from common.tests.templates import check_get_all
from django.test import Client
from django.urls import reverse
from game.models import GameInstance
from game.tests.schemas import game_instance_schema, game_schema


@pytest.mark.django_db
def test_get_games(client: Client, schema_name: str, token: str) -> None:
    """
    Get data from games endpoint and validate response schema
    """
    url = reverse("game-list-create", kwargs={"schema_name": schema_name})
    assert check_get_all(client, url, token, game_schema)


@pytest.mark.django_db
def test_get_game_instances(
    client: Client, schema_name: str, token: str, game_instance1: GameInstance
) -> None:
    """
    Get data from game instances endpoint and validate response schema
    """
    url = reverse("game-instance-list-create", kwargs={"schema_name": schema_name})
    assert check_get_all(client, url, token, game_instance_schema)
