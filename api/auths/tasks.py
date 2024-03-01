from config.celery import app
from django.utils import timezone
from django_tenants.utils import tenant_context
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from tenants.models import Tenant


@app.task
def clear_expired_outstanding_tokens(**args):
    """
    Deletes all expired outstading tokens
    """
    tenants = Tenant.objects.exclude(schema_name="public").filter(is_ready=True)
    # for every tenant that's ready
    for tenant in tenants:
        with tenant_context(tenant):
            OutstandingToken.objects.filter(expires_at__lt=timezone.now()).delete()
