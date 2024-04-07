from django.db.models.signals import post_save
from django.dispatch import receiver
from game.models import Game, GameRule, GameState
from shop.models import Shop


@receiver(post_save, sender=Shop)
def handle_model_creation(sender, instance, created, **kwargs):
    if created:
        # create game states for the shop
        games = Game.objects.all()
        for game in games:
            game_rule = GameRule.objects.get(game=game, name=f"{game.name}_default")
            GameState.objects.create(game=game, shop=instance, game_rule=game_rule)
