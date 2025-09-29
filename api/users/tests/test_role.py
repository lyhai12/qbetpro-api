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
from users.models import Role
from users.tests.schemas import role_schema


@pytest.mark.django_db
def test_get_roles(
    client: Client,
    schema_name: str,
    token: str,
) -> None:
    """
    Get data from roles endpoint and validate response schema
    """
    url = reverse("role-list-create", kwargs={"schema_name": schema_name})
    assert check_get_all(client, url, token, role_schema)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {
                "name": "custom_admin",  # Valid role
                "is_immutable": True,
            },
            201,
        ],
        [
            {
                "name": "",  # Empty name should fail
                "is_immutable": False,
            },
            400,
        ],
        [
            {
                "is_immutable": False,  # Missing name should fail
            },
            400,
        ],
        [
            {
                "name": "admin",  # Duplicate name should fail if "admin" already exists
                "is_immutable": False,
            },
            400,
        ],
    ],
)
def test_create_role(
    client: Client, schema_name: str, token: str, data: dict, status: int
) -> None:
    """Test the create role endpoint and validate response"""
    url = reverse("role-list-create", kwargs={"schema_name": schema_name})
    assert check_post(client, url, token, role_schema, data, status)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data, status",
    [
        [
            {
                "name": "custom_admin2",
                "is_immutable": True,
            },
            200,
        ],
        [
            {
                "name": "custom_admin3",
                "is_immutable": False,
            },
            200,
        ],
        [
            {
                "name": "admin",  # role name already exists
                "is_immutable": False,
            },
            400,
        ],
    ],
)
def test_update_role(
    client: Client,
    schema_name: str,
    token: str,
    custom_role: Role,
    data: dict,
    status: int,
) -> None:
    """Test the update role endpoint and validate response"""
    url = reverse(
        "role-detail", kwargs={"schema_name": schema_name, "pk": custom_role.id}
    )
    assert check_patch(client, url, token, role_schema, data, status)
    # check is_immutable never changes with api updates
    updated_role = Role.objects.get(id=custom_role.id)
    assert custom_role.is_immutable == updated_role.is_immutable
    if status < 400:
        model = Role.objects.get(id=custom_role.id)
        data.pop("is_immutable", None)
        assert check_db_update(data, model)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "status",
    [
        204,
    ],
)
def test_delete_role(
    client: Client, schema_name: str, token: str, custom_role: Role, status: int
) -> None:
    """Test the update role endpoint and validate response"""
    url = reverse(
        "role-detail", kwargs={"schema_name": schema_name, "pk": custom_role.id}
    )
    assert check_delete(client, url, token, status, Role)
