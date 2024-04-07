from django.db.models.signals import post_save
from django.dispatch import receiver
from game.models import Game, GameRule, GameState
from shop.models import Shop


@receiver(post_save, sender=Game)
def handle_model_creation(sender, instance, created, **kwargs):
    if created:
        # create game states for all shops
        shops = Shop.objects.all()
        for shop in shops:
            game_rule = GameRule.objects.get(
                game=instance, name=f"{instance.name}_default"
            )
            GameState.objects.create(game=instance, shop=shop, game_rule=game_rule)
