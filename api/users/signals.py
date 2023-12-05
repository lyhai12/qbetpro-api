from django.db.models.signals import post_delete
from django.dispatch import receiver
from tenants.models import AllTenantUser

from .models import User


@receiver(post_delete, sender=User)
def handler(sender, instance, **kwargs):
    try:
        AllTenantUser.objects.get(username=instance.username).delete()
    except Exception:
        pass
