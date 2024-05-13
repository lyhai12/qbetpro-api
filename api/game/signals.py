from django.db.models.signals import post_save
from django.dispatch import receiver
from game.models import Game


@receiver(post_save, sender=Game)
def handle_model_creation(sender, instance, created, **kwargs):
    pass
