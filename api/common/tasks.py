import socket

from celery import shared_task
from celery.signals import task_failure
from django.conf import settings
from django.core.mail import send_mail


@shared_task
def send_mail_async(**kwargs) -> None:
    send_mail(**kwargs)


def custom_mail_admins(
    subject=str, message=str, fail_silently=False, connection=None, html_message=None
):
    """Send a message to the admins, as defined by the ADMINS setting."""
    if not settings.ADMINS:
        return
    if not all(isinstance(a, (list, tuple)) and len(a) == 2 for a in settings.ADMINS):
        raise ValueError("The ADMINS setting must be a list of 2-tuples.")
    send_mail_async.delay(
        subject=subject,
        message=message,
        from_email="y23hree@gmail.com",
        recipient_list=[a[1] for a in settings.ADMINS],
        fail_silently=fail_silently,
        html_message=html_message,
    )


@task_failure.connect()
def celery_task_failure_email(**kwargs):
    """celery 4.0 onward has no method to send emails on failed tasks
    so this event handler is intended to replace it
    """
    subject = "[Django][{queue_name}@{host}] Error: Task {sender.name} ({task_id}): {exception}".format(  # noqa
        queue_name="celery",  # `sender.queue` doesn't exist in 4.1?
        host=socket.gethostname(),
        **kwargs
    )
    message = "Task {sender.name} with id {task_id} raised exception: {exception!r}Task was called with args: {args} kwargs: {kwargs}.The contents of the full traceback was:{einfo}".format(  # noqa
        **kwargs
    )
    custom_mail_admins(subject, message)
