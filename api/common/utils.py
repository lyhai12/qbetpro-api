from datetime import datetime, time, timedelta

from django.conf import settings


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
