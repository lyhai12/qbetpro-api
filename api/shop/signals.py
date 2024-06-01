from django.db.models.signals import post_save
from django.dispatch import receiver
from shop.models import Shop


@receiver(post_save, sender=Shop)
def handle_model_creation(sender, instance, created, **kwargs):
    if created:
        pass
