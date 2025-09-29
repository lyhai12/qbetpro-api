import factory
from faker import Faker
from tenants.models import AllTenantUser, Domain, Tenant

fake = Faker()


class TenantFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Tenant

    name = "public"
    schema_name = "public"
    admin_username = "user1"
    admin_email = "user1@test.com"
    admin_password = "default_password"


class DomainFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Domain

    domain = "public"
    tenant = factory.SubFactory(TenantFactory)


class AllTenantUserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = AllTenantUser

    username = "user1"
    tenant = factory.SubFactory(TenantFactory)
