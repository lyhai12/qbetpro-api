import json

from django.conf import settings
from django.core.exceptions import DisallowedHost
from django.db import connection
from django.http import HttpResponse
from django_tenants.middleware.main import TenantMainMiddleware
from rest_framework.exceptions import AuthenticationFailed
from tenants.models import AllTenantUser, Domain, Tenant

if settings.SUB_DOMAIN_ROUTING:
    login_path = "/api/v1/auth/login/"
else:
    login_path = "/api/v1/public/auth/login/"


class CustomTenantMainMiddleware(TenantMainMiddleware):
    def get_tenant(self, hostname):
        try:
            domain = Domain.objects.select_related("tenant").get(domain=hostname)
            tenant = domain.tenant
            return tenant
        except Exception:
            raise Tenant.DoesNotExist

    def get_tenant_with_req(self, request):
        try:
            schema_name = self.schema_name_from_req(request)
        except Exception:
            raise Tenant.DoesNotExist
        tenant = Tenant.objects.get(schema_name=schema_name)
        return tenant

    def schema_name_from_req(self, req):
        req_path = req.path.strip()
        req_paths = req_path.split("/")
        schema_name = req_paths[3]
        return schema_name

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
        if request.path == login_path:
            try:
                raw_body_decoded = request.body.decode("utf-8")
                body = json.loads(raw_body_decoded)
                username = body["username"]
                user = AllTenantUser.objects.get(username=username)
                tenant = user.tenant
            except AllTenantUser.DoesNotExist:
                return HttpResponse(
                    json.dumps({"non-field-errors": ["User doesn't exist."]}),
                    status=400,
                )
            except Tenant.DoesNotExist:
                self.no_tenant_found(request, hostname)
                return
            except Exception:
                return HttpResponse(
                    json.dumps({"non-field-errors": ["Incorrect data supplied."]}),
                    status=400,
                )
        else:
            try:
                # get tenant based on subdomain or path
                if settings.SUB_DOMAIN_ROUTING:
                    tenant = self.get_tenant(hostname)
                else:
                    tenant = self.get_tenant_with_req(request)
                self.is_tenant_active(tenant)
            except Tenant.DoesNotExist:
                self.no_tenant_found(request, hostname)
                return
            except AuthenticationFailed as e:
                return HttpResponse(
                    json.dumps({"detail": e.detail}), status=e.status_code
                )

        tenant.domain_url = hostname
        request.tenant = tenant
        connection.set_tenant(request.tenant)
        self.setup_url_routing(request)
