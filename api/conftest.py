import pytest
from pytest_factoryboy import register
from users.tests.factories import UserFactory

register(UserFactory)


@pytest.fixture
def user_admin(db, user_factory):
    user_admin = user_factory.create()
    return user_admin
