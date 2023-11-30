from django_tenants.middleware.main import TenantMainMiddleware


class CustomTenantMainMiddleware(TenantMainMiddleware):
    def get_tenant(self, domain_model, hostname):
        domain = domain_model.objects.select_related("tenant").get(domain=hostname)
        tenant = domain.tenant
        if not tenant.is_active:
            raise domain_model.DoesNotExist()
        return tenant
