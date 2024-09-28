from common.tests.schemas import error_schema
from common.tests.utils import get_paginated_schema
from django.db.models import Model
from django.test import Client
from jsonschema import validate


def check_get_all(client: Client, url: str, token: str, model_schema: dict) -> bool:
    """Validate get_all requests"""
    res = client.get(url)
    # Token must be supplied
    assert res.status_code == 401
    # Send request with token in header
    res = client.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
        },
    )
    assert res.status_code == 200
    # Check structure of response
    validate(res.data, get_paginated_schema(model_schema))
    return True


def check_post(
    client: Client, url: str, token: str, model_schema: dict, data: dict, status: int
) -> bool:
    """Test the create endpoint and validate responses"""

    # Test creating without authentication token
    res = client.post(url, content_type="application/json", data=data)
    assert res.status_code == 401  # Unauthorized without token

    # Test creating with authentication token
    res = client.post(
        url,
        content_type="application/json",
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    # Assert response status
    assert res.status_code == status

    # Validate response schema based on the status code
    if status == 400:
        validate(res.json(), error_schema)
    else:
        validate(res.json(), model_schema)
    return True


def check_update(
    client: Client,
    url: str,
    token: str,
    model_schema: dict,
    data: dict,
    status: int,
    method: str = "put",
) -> bool:
    """Test the create endpoint and validate responses"""

    # Create without authentication token
    if method == "put":
        res = client.put(path=url, content_type="application/json", data=data)
    else:
        res = client.patch(path=url, content_type="application/json", data=data)
    assert res.status_code == 401  # Unauthorized without token

    kwargs = {
        "path": url,
        "content_type": "application/json",
        "data": data,
        "headers": {
            "Authorization": f"Bearer {token}",
        },
    }

    # Update with authentication token
    if method == "put":
        res = client.put(**kwargs)
    else:
        res = client.patch(**kwargs)

    # Assert response status
    assert res.status_code == status

    # Validate response schema based on the status code
    if status == 400:
        validate(res.json(), error_schema)
    else:
        validate(res.json(), model_schema)
    return True


def check_put(
    client: Client,
    url: str,
    token: str,
    model_schema: dict,
    data: dict,
    status: int,
) -> bool:
    return check_update(
        client=client,
        url=url,
        token=token,
        model_schema=model_schema,
        data=data,
        status=status,
        method="put",
    )


def check_patch(
    client: Client,
    url: str,
    token: str,
    model_schema: dict,
    data: dict,
    status: int,
) -> bool:
    return check_update(
        client=client,
        url=url,
        token=token,
        model_schema=model_schema,
        data=data,
        status=status,
        method="patch",
    )


def check_delete(
    client: Client, url: str, token: str, status: int, model_manager: Model
) -> bool:
    """Validate delete api request"""
    init_count = model_manager.objects.all().count()
    # test deleting user without authentication token
    res = client.delete(url)
    assert res.status_code == 401
    # delete user and check count is lower by one
    res = client.delete(
        url,
        headers={
            "Authorization": f"Bearer {token}",
        },
    )
    assert res.status_code == status
    if status != 204:
        return True
    # check updated data is reflected in database
    new_count = model_manager.objects.all().count()
    assert init_count - 1 == new_count
    return True


def check_db_update(data: dict, model: Model) -> bool:
    for k, v in data.items():
        assert getattr(model, k) == v
    return True
