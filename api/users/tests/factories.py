import factory
from faker import Faker
from users.models import Role, User

fake = Faker()


class RoleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Role

    name = "admin"


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = fake.name()
    role = factory.SubFactory(RoleFactory)
    first_name = fake.name()
    last_name = fake.name()
