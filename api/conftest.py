import pytest
from django.core.management import call_command
from game.models import Game
from game.tests.factories import GameFactory, GameInstanceFactory
from pytest_factoryboy import register
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from shop.tests.factories import JackpotFactory, ShopFactory
from tenants.models import Tenant
from tenants.tests.factories import AllTenantUserFactory, DomainFactory, TenantFactory
from users.models import Role
from users.tests.factories import RoleFactory, UserFactory

register(RoleFactory)
register(UserFactory)
register(DomainFactory)
register(TenantFactory)
register(AllTenantUserFactory)
register(ShopFactory)
register(JackpotFactory)
register(GameFactory)
register(GameInstanceFactory)


@pytest.fixture(scope="session", autouse=True)
def initialize_data(django_db_setup, django_db_blocker):
    """First setup to initialize data using management commands

    Args:
        django_db_setup (_type_): _description_
        django_db_blocker (_type_): _description_
    """
    with django_db_blocker.unblock():
        print("INITIALIZING DATA")
        call_command("init_public_tenant")
        call_command("init_permissions")
        call_command("init_public_games")


@pytest.fixture
def schema_name():
    return "public"


@pytest.fixture
def user1(db, user_factory, all_tenant_user_factory):
    role = Role.objects.get(name="admin")
    user = user_factory.create(username="user1", role=role)
    # update all tenant users
    tenant = Tenant.objects.get(schema_name="public")
    all_tenant_user_factory.create(username=user.username, tenant=tenant)
    return user


@pytest.fixture
def token(db, user1):
    # Create access_token for user1
    t = TokenObtainPairSerializer.get_token(user=user1)
    return str(t.access_token)


@pytest.fixture
def custom_role(db, role_factory):
    custom_role = role_factory.create(name="custom_role", is_immutable=False)
    return custom_role


@pytest.fixture
def shop1(db, user1, shop_factory):
    shop1 = shop_factory.create(name="shop1", agent=user1)
    return shop1


@pytest.fixture
def cashier1(db, user_factory, shop1, all_tenant_user_factory):
    role = Role.objects.get(name="cashier")
    user = user_factory.create(username="shop1.cashier1", role=role, shop=shop1)
    # update all tenant users
    tenant = Tenant.objects.get(schema_name="public")
    all_tenant_user_factory.create(username=user.username, tenant=tenant)
    return user


@pytest.fixture
def game_instance_keno(db, shop1, jackpot_factory, game_instance_factory):
    keno = Game.objects.get(name="keno")
    game_instance = game_instance_factory.create(shop=shop1, game=keno)
    return game_instance
