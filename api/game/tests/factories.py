import factory
from django.utils import timezone
from faker import Faker
from game.models import Game, GameInstance
from shop.tests.factories import JackpotFactory, ShopFactory

fake = Faker()


class GameFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Game

    name = "keno"
    icon = "/keno.icon"
    init_number = 5000
    is_active = True
    created_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)


class GameInstanceFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = GameInstance

    game = factory.SubFactory(GameFactory)
    game_number = 123
    status = "OPEN"
    result = ""
    shop = factory.SubFactory(ShopFactory)
    jackpot = factory.SubFactory(JackpotFactory, null=True)
    metadata = factory.Dict({"key": "value"})
    created_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)
    result_timestamp = factory.LazyFunction(timezone.now)
