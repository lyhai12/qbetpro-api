import time
from datetime import datetime

from celery import shared_task
from common.utils import update_game
from django.core.mail import send_mail


@shared_task
def send_mail_async(**args):
    send_mail(**args)


@shared_task
def manage_keno(**args):
    cdm = 2
    while True:
        now = datetime.now()
        rem = (now.minute + 1) % cdm
        sec = now.second
        if rem == 0 and sec > 55 and sec < 59:
            update_game()
            time.sleep((cdm * 60) - 5)
        else:
            time.sleep(1)
