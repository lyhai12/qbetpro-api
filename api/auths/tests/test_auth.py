import pytest
from auths.tests.schemas import login_schema
from common.tests.schemas import error_schema
from django.test import Client
from django.urls import reverse
from jsonschema import validate
from users.models import User


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        # [
        #     {
        #         "username": "user2",  # unknown username
        #         "password": "default_password",
        #     },
        #     400,
        # ], # todo: enable after response header content-type is corrected
        [
            {
                "username": "existing",
                "password": "default_password123",  # wrong password
            },
            400,
        ],
        [
            {
                "username": "existing",
                "password": "default_password",
            },
            201,
        ],
    ],
)
def test_login(
    db, client: Client, schema_name: str, user1: User, data: dict, status: int
) -> None:
    """Test login endpoint and validate response"""
    username = data.get("username", None)
    if username is not None and username == "existing":
        user = User.objects.all().first()
        data["username"] = user.username

    url = reverse("login", kwargs={"schema_name": schema_name})
    res = client.post(
        url,
        content_type="application/json",
        data=data,
    )

    # Assert response status
    assert res.status_code == status

    # Validate response schema based on the status code
    if status == 400:
        validate(res.json(), error_schema)
    else:
        validate(res.json(), login_schema)


# def test_logout(client: Client, schema_name: str, token: str) -> None:
#     """Test logout endpoint and validate response"""
#     url = reverse("logout", kwargs={"schema_name": schema_name})
#     # TODO: send logout request
#     res = client.post(
#         url,
#         content_type="application/json",
#         headers={
#             "Authorization": f"Bearer {token}",
#         },
#     )
#     # validate response
#     assert True
