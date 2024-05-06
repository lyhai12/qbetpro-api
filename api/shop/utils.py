from django.db.models import Case, Count, F, IntegerField, Sum, When

report_cols = [
    {
        "name": "shop_name",
        "fn": lambda qs: qs.annotate(shop_name=F("shop__name")),
    },
    {
        "name": "stakes",
        "fn": lambda qs: qs.annotate(stakes=Sum("bets__bet_items__stake", default=0)),
    },
    {
        "name": "stake_count",
        "fn": lambda qs: qs.annotate(stake_count=Count("bets__bet_items")),
    },
    {
        "name": "slip_count",
        "fn": lambda qs: qs.annotate(slip_count=Count("bets__id", distinct=True)),
    },
    {
        "name": "wins",
        "fn": lambda qs: qs.annotate(wins=Sum("bets__bet_items__win", default=0)),
    },
    {
        "name": "win_count",
        "fn": lambda qs: qs.annotate(
            win_count=Count(
                Case(
                    When(bets__bet_items__win__gt=0, then=1),
                    output_field=IntegerField(),
                )
            )
        ),
    },
    {
        "name": "cancellations",
        "fn": lambda qs: qs.annotate(
            cancellations=Sum("cancelles__bet_items__stake", default=0)
        ),
    },
    {
        "name": "cancellation_count",
        "fn": lambda qs: qs.annotate(cancellation_count=Count("cancelles__bet_items")),
    },
    {
        "name": "redeemed",
        "fn": lambda qs: qs.annotate(
            redeemed=Sum("redeems__bet_items__stake", default=0)
        ),
    },
    {
        "name": "redeemed_count",
        "fn": lambda qs: qs.annotate(redeemed_count=Count("redeems__bet_items")),
    },
    {
        "name": "unclaimed",
        "fn": lambda qs: qs.annotate(unclaimed=F("wins") - F("redeemed")),
    },
    {
        "name": "end_balance",
        "fn": lambda qs: qs.annotate(end_balance=F("stakes") - F("redeemed")),
    },
]
