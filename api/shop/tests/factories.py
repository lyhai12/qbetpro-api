from decimal import Decimal

import factory
from django.utils import timezone
from factory import fuzzy
from faker import Faker
from shop.models import REGIONS, Jackpot, Shop  # noqa
from users.tests.factories import UserFactory

fake = Faker()


class ShopFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Shop

    name = factory.Sequence(lambda n: f"shop{n}")
    min_stake = factory.LazyFunction(lambda: Decimal("10.00"))
    max_stake = factory.LazyFunction(lambda: Decimal("1000.00"))
    deposit = factory.LazyFunction(lambda: Decimal("0.00"))
    min_retaintion = fuzzy.FuzzyInteger(0, 100)
    max_retaintion = fuzzy.FuzzyInteger(0, 100)
    duration = fuzzy.FuzzyChoice(["hourly", "daily", "weekly", "monthly"])
    region = fuzzy.FuzzyChoice(REGIONS)
    commission = fuzzy.FuzzyInteger(1, 100)
    agent = factory.SubFactory(UserFactory)
    is_active = True
    created_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)


class JackpotFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Jackpot

    amount = factory.LazyFunction(lambda: Decimal("1000.00"))
    accessed_at = factory.LazyFunction(timezone.now)
    is_active = True
    shop = factory.SubFactory(ShopFactory)
    type = "user"
    activation_time = factory.LazyFunction(timezone.now)
    created_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)
