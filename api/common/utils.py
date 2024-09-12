from datetime import datetime, time, timedelta

from common.tasks import send_mail_async
from django.conf import settings
from django.utils.log import AdminEmailHandler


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


class CustomAdminEmailHandler(AdminEmailHandler):
    def send_mail(self, subject, message, *args, **kwargs) -> None:
        temp_kwargs = kwargs
        temp_kwargs["connection"] = self.connection()
        custom_mail_admins(subject, message, *args, **temp_kwargs)


def get_start_end_dates(params: dict) -> tuple[datetime, datetime]:
    date_format = settings.DATE_FORMAT
    today = datetime.now().date()
    tomorrow = today + timedelta(1)
    start = datetime.combine(today, time())
    end = datetime.combine(tomorrow, time())
    from_date = params.get("from", None)
    to_date = params.get("to", None)

    if from_date is not None and to_date is not None:
        start = datetime.strptime(from_date, date_format)
        end = datetime.strptime(to_date, date_format)
    # include utc+3
    start = start - timedelta(hours=3)
    end = end - timedelta(hours=3)
    return start, end
