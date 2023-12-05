import json

from django.core.exceptions import DisallowedHost
from django.db import connection
from django.http import HttpResponse
from django_tenants.middleware.main import TenantMainMiddleware
from django_tenants.utils import get_tenant_domain_model
from rest_framework.exceptions import AuthenticationFailed
from tenants.models import AllTenantUser


class CustomTenantMainMiddleware(TenantMainMiddleware):
    def get_tenant(self, domain_model, hostname):
        domain = domain_model.objects.select_related("tenant").get(domain=hostname)
        tenant = domain.tenant
        return tenant

    def is_tenant_active(self, tenant):
        # check if tenant is active
        if not tenant.is_active:
            # raise domain_model.DoesNotExist()
            raise AuthenticationFailed(detail="Operator is blocked.", code=401)

    def process_request(self, request):
        # Connection needs first to be at the public schema, as this is where
        # the tenant metadata is stored.

        connection.set_schema_to_public()
        try:
            hostname = self.hostname_from_request(request)
        except DisallowedHost:
            from django.http import HttpResponseNotFound

            return HttpResponseNotFound()

        tenant = None
        # if request is to login route, get the tenant directly from username
        if request.path == "/api/v1/auth/login/":
            print("LOGIN.....")
            try:
                raw_body_decoded = request.body.decode("utf-8")
                body = json.loads(raw_body_decoded)
                username = body.get("username", None)
                if username is not None:
                    user = AllTenantUser.objects.get(username=username)
                    tenant = user.tenant
            except Exception:
                pass

        domain_model = get_tenant_domain_model()
        try:
            if tenant is None:
                tenant = self.get_tenant(domain_model, hostname)
            self.is_tenant_active(tenant)
        except domain_model.DoesNotExist:
            self.no_tenant_found(request, hostname)
            return
        except AuthenticationFailed as e:
            return HttpResponse(json.dumps({"detail": e.detail}), status=e.status_code)

        tenant.domain_url = hostname
        request.tenant = tenant
        connection.set_tenant(request.tenant)
        self.setup_url_routing(request)
