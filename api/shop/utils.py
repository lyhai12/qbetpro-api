from datetime import datetime, time, timedelta

from django.conf import settings
from django.db.models import Count, F, Q, Sum

report_cols = [
    {
        "name": "shop_name",
        "fn": lambda qs, **kwargs: qs.annotate(shop_name=F("shop__name")),
    },
    {
        "name": "stakes",
        "fn": lambda qs, **kwargs: qs.annotate(
            stakes=Sum(
                "bets__bet_items__stake",
                default=0,
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "stake_count",
        "fn": lambda qs, **kwargs: qs.annotate(
            stake_count=Count(
                "bets__bet_items",
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "slip_count",
        "fn": lambda qs, **kwargs: qs.annotate(
            slip_count=Count(
                "bets__id",
                distinct=True,
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "wins",
        "fn": lambda qs, **kwargs: qs.annotate(
            wins=Sum(
                "bets__bet_items__win",
                default=0,
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "win_count",
        "fn": lambda qs, **kwargs: qs.annotate(
            win_count=Count(
                "bets__bet_items",
                filter=Q(bets__bet_items__win__gt=0, **kwargs),
            )
        ),
    },
    {
        "name": "cancellations",
        "fn": lambda qs, **kwargs: qs.annotate(
            cancellations=Sum(
                "cancelles__bet_items__stake",
                default=0,
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "cancellation_count",
        "fn": lambda qs, **kwargs: qs.annotate(
            cancellation_count=Count(
                "cancelles__bet_items",
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "redeemed",
        "fn": lambda qs, **kwargs: qs.annotate(
            redeemed=Sum(
                "redeems__bet_items__stake",
                default=0,
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "redeemed_count",
        "fn": lambda qs, **kwargs: qs.annotate(
            redeemed_count=Count(
                "redeems__bet_items",
                filter=Q(**kwargs),
            )
        ),
    },
    {
        "name": "unclaimed",
        "fn": lambda qs, **kwargs: qs.annotate(unclaimed=F("wins") - F("redeemed")),
    },
    {
        "name": "end_balance",
        "fn": lambda qs, **kwargs: qs.annotate(end_balance=F("stakes") - F("redeemed")),
    },
]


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
