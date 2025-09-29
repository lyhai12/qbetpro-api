import factory
from django.contrib.auth.hashers import make_password
from faker import Faker
from users.models import Role, User

fake = Faker()


class RoleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Role

    name = "custom_admin"
    is_immutable = False


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    role = factory.SubFactory(RoleFactory)
    # shop = factory.SubFactory("shop.tests.factories.ShopFactory", null=True)
    first_name = fake.name()
    last_name = fake.name()
    password = factory.LazyAttribute(lambda obj: make_password("default_password"))
