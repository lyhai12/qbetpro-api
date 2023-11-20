import datetime
import time

from celery import shared_task
from common import game_constants
from common.utils import create_keno_result, update_bets
from django.core.mail import send_mail
from game.models import Game, GameInstance


@shared_task
def send_mail_async(**args):
    send_mail(**args)


@shared_task
def manage_keno(**args):
    cdm = game_constants.KENO_CDM
    while True:
        now = datetime.datetime.now()
        rem = (now.minute + 1) % cdm
        sec = now.second
        if rem == 0 and sec > 55 and sec < 59:
            keno = Game.objects.get(name="keno")
            # get last keno game of today
            today = datetime.datetime.now(datetime.timezone.utc)
            start_date = datetime.datetime(
                year=today.year,
                month=today.month,
                day=today.day,
                hour=0,
                minute=0,
                second=0,
            )
            last_game = GameInstance.objects.filter(
                game=keno, created_at__gt=start_date
            ).order_by("-created_at")[:1]
            # check if last game exists, upadte the result
            # if no last game exists just pass to creating
            if not last_game:
                # init game number and create a new game instance
                keno.game_number = game_constants.KENO_INIT_NUMBER
                keno.save()
            else:
                last_game = last_game[0]
                rand_results = create_keno_result()
                last_game.result = ",".join(map(str, rand_results))
                last_game.status = "CLOSED"
                last_game.save()
                async_update_bets.delay(args=[last_game.id])
            # create new keno game
            keno.games_today += 1
            keno.save()
            GameInstance.objects.create(game=keno, game_number=keno.games_today)
            time.sleep((cdm * 60) - 5)
        else:
            time.sleep(1)


@shared_task
def async_update_bets(**args):
    update_bets(args["args"][0])
