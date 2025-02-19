import pytest
from common.tests.templates import (
    check_db_update,
    check_delete,
    check_get_all,
    check_patch,
    check_post,
)
from django.test import Client
from django.urls import reverse
from shop.models import Shop
from shop.tests.schemas import shop_schema
from users.models import User


@pytest.mark.django_db
def test_get_shops(client: Client, schema_name: str, token: str, shop1: Shop) -> None:
    """
    Get data from shops endpoint and validate response schema
    """
    url = reverse("shop-list-create", kwargs={"schema_name": schema_name})
    assert check_get_all(client, url, token, shop_schema)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {
                "name": "shop2",
                "commission": 10,
                "min_retaintion": 10,
                "max_retaintion": 15,
                "duration": "daily",
                "agent": "existing",
                "region": "Addis Ababa",
                "is_active": True,
            },
            400,  # missing min and max stake
        ],
        [
            {
                "name": "uniqueshop1",
                "commission": 10,
                "min_stake": 10.00,
                "max_stake": 1000.00,
                "min_retaintion": 10,
                "max_retaintion": 15,
                "duration": "daily",
                "agent": "existing",
                "region": "Addis Ababa",
                "is_active": True,
            },
            201,
        ],
        [
            {
                "name": "existing",
                "commission": 10,
                "min_stake": 10.00,
                "max_stake": 1000.00,
                "min_retaintion": 10,
                "max_retaintion": 15,
                "duration": "daily",
                "agent": "existing",
                "region": "Addis Ababa",
                "is_active": True,
            },
            400,  # shop exists
        ],
    ],
)
def test_create_shop(
    db,
    client: Client,
    schema_name: str,
    token: str,
    data: dict,
    status: int,
    shop1: Shop,
) -> None:
    """Test the create shop endpoint and validate response"""
    shop_name = data.get("name", None)
    if shop_name is not None and shop_name == "existing":
        shop = Shop.objects.all().first()
        data["name"] = shop.name
    agent_username = data.get("agent", None)
    if agent_username is not None and agent_username == "existing":
        user = User.objects.all().first()
        data["agent"] = user.username
    url = reverse("shop-list-create", kwargs={"schema_name": schema_name})
    assert check_post(client, url, token, shop_schema, data, status)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {"name": "shop13", "is_active": True},
            200,
        ],
    ],
)
def test_update_shop(
    client: Client,
    schema_name: str,
    token: str,
    shop1: Shop,
    data: dict,
    status: int,
) -> None:
    """Test the update shop endpoint and validate response"""
    url = reverse("shop-detail", kwargs={"schema_name": schema_name, "pk": shop1.id})
    assert check_patch(client, url, token, shop_schema, data, status)
    if status < 400:
        model = Shop.objects.get(id=shop1.id)
        assert check_db_update(data, model)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "status",
    [
        204,
    ],
)
def test_delete_shop(
    client: Client, schema_name: str, token: str, shop1: Shop, status: int
) -> None:
    """Test the update shop endpoint and validate response"""
    url = reverse("shop-detail", kwargs={"schema_name": schema_name, "pk": shop1.id})
    assert check_delete(client, url, token, status, Shop)
