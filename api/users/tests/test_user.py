import pytest
from common.tests.schemas import error_schema
from common.tests.templates import (
    check_db_update,
    check_delete,
    check_get_all,
    check_patch,
    check_post,
)
from django.test import Client
from django.urls import reverse
from jsonschema import validate
from shop.models import Shop
from users.models import User
from users.tests.schemas import user_schema


@pytest.mark.django_db
def test_get_roles(
    client: Client,
    schema_name: str,
    token: str,
) -> None:
    """
    Get data from users endpoint and validate response schema
    """
    url = reverse("user-list-create", kwargs={"schema_name": schema_name})
    assert check_get_all(client, url, token, user_schema)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {
                "username": "user2",
                "is_active": True,
                "role": "admin",
            },
            400,
        ],
        [
            {
                "username": "user2",
                "password": "1234",
                "is_active": True,
                "role": "admin",
            },
            400,
        ],
        [
            {
                "username": "existing",  # existing username
                "password": "#12384598sdf1",
                "is_active": True,
                "role": "admin",
            },
            400,
        ],
        [
            {
                "username": "user2",
                "password": "#12384598sdf1",
                "is_active": True,
                "role": "admin",
            },
            201,
        ],
    ],
)
def test_create_user(
    client: Client, schema_name: str, token: str, data: dict, status: int
) -> None:
    """Test the create user endpoint and validate response"""
    username = data.get("username", None)
    if username is not None and username == "existing":
        user = User.objects.all().first()
        data["username"] = user.username
    url = reverse("user-list-create", kwargs={"schema_name": schema_name})
    assert check_post(client, url, token, user_schema, data, status)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {
                "username": "existing",  # user exists
                "password": "#12384598sdf1",
                "is_active": True,
                "role": "cashier",
                # TODO: check for shop presence on api, when role=cashier|supervisor
            },
            400,
        ],
        [
            {
                "username": "shop1.cashier1",
                "password": "#12384598sdf1",
                "is_active": True,
                "role": "cashier",
                "shop": "existing",
            },
            201,
        ],
    ],
)
def test_create_cashier(
    db,
    client: Client,
    schema_name: str,
    token: str,
    data: dict,
    status: int,
    shop1: Shop,
) -> None:
    """Test the create cashier endpoint and validate response"""
    shop_name = data.get("shop", None)
    if shop_name is not None and shop_name == "existing":
        shop = Shop.objects.all().first()
        data["shop"] = shop.name
    username = data.get("username", None)
    if username is not None and username == "existing":
        user = User.objects.all().first()
        data["username"] = user.username
    url = reverse("user-list-create", kwargs={"schema_name": schema_name})
    assert check_post(client, url, token, user_schema, data, status)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {
                "username": "updated_user",
                "is_active": False,
                "password": "#123456789ab",
            },
            200,
        ],
    ],
)
def test_update_user(
    client: Client,
    schema_name: str,
    token: str,
    user1: User,
    data: dict,
    status: int,
) -> None:
    """Test the update user endpoint and validate response"""
    url = reverse("user-detail", kwargs={"schema_name": schema_name, "pk": user1.id})
    assert check_patch(client, url, token, user_schema, data, status)
    if status < 400:
        model = User.objects.get(id=user1.id)
        if "password" in data:
            data.pop("password")
            data["password_changed"] = True
        assert check_db_update(data, model)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "status",
    [
        204,
    ],
)
def test_delete_user(
    client: Client, schema_name: str, token: str, cashier1: User, status: int
) -> None:
    """Test the update user endpoint and validate response"""
    url = reverse("user-detail", kwargs={"schema_name": schema_name, "pk": cashier1.id})
    assert check_delete(client, url, token, status, User)


@pytest.mark.django_db
def test_update_password(db, client: Client, user1: User, token: str) -> None:
    """Change password using api endpoint and validate"""
    url = reverse("password-update", kwargs={"schema_name": "public"})
    data = {"current_password": "default_password", "new_password": "#123456789a"}
    # test updating password without authentication token
    res = client.put(url, content_type="application/json", data=data)
    assert res.status_code == 401

    # update password with wrong data
    res = client.put(
        url,
        content_type="application/json",
        headers={
            "Authorization": f"Bearer {token}",
        },
        data={**data, "current_password": None},
    )
    assert res.status_code == 400
    validate(res.data, error_schema)

    # update password
    res = client.put(
        url,
        content_type="application/json",
        headers={
            "Authorization": f"Bearer {token}",
        },
        data=data,
    )
    assert res.status_code == 200
    # validate password change is reflected
    user1 = User.objects.get(id=user1.id)
    assert user1.check_password(data["new_password"])
    # because password has been changed by the owner
    # password_changed will be false and no need to ask for new password on login
    assert user1.password_changed is False
