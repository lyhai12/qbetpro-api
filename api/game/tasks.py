from datetime import datetime, time, timedelta

from config.celery import app
from django_tenants.utils import get_tenant_model, tenant_context
from game.models import Game, GameInstance
from shop.models import Shop

from . import game_constants
from .utils import update_game_instance


@app.task
def manage_keno(**args):
    # for every tenant that's ready
    for tenant in (
        get_tenant_model().objects.exclude(schema_name="public").filter(is_ready=True)
    ):
        with tenant_context(tenant):
            # if keno game exists
            if Game.objects.filter(name="keno").exists():
                now = datetime.now()
                keno = Game.objects.get(name="keno")
                # for every shop run game instance
                shops = Shop.objects.all()
                for shop in shops:
                    # get last keno game of today
                    today = now.date()
                    tomorrow = today + timedelta(1)
                    start = datetime.combine(today, time())
                    end = datetime.combine(tomorrow, time())

                    last_game = GameInstance.objects.filter(
                        shop=shop,
                        game=keno,
                        created_at__lte=end,
                        created_at__gte=start,
                    ).order_by("-created_at")[:1]
                    # check if last game exists, upadte the result
                    # if no last game exists just pass to creating
                    if not last_game:
                        # init game number and create a new game instance
                        game_number = game_constants.KENO_INIT_NUMBER
                    else:
                        last_game = last_game[0]
                        game_number = last_game.game_number + 1
                        async_update_game_instance.delay(args=[last_game.id])
                    # create new keno game
                    result_timestamp = datetime.now() + timedelta(
                        minutes=game_constants.KENO_CDM
                    )
                    GameInstance.objects.create(
                        shop=shop,
                        game=keno,
                        game_number=game_number,
                        result_timestamp=result_timestamp,
                    )


@app.task
def async_update_game_instance(**args):
    update_game_instance(args["args"][0])
