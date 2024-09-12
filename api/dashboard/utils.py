from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from bet.models import BetItem
from common.constants import REGIONS
from dateutil.relativedelta import relativedelta
from django.db.models import Case, Count, F, Model, Q, Sum, Value, When
from shop.models import Shop
from users.models import User


def get_balance(date: Optional[datetime], shop: int = None):
    # return balance based on time filter
    qs = BetItem.objects.all()

    if shop is not None:
        qs = qs.filter(bet__shop__id=shop)

    if date is not None:
        qs = qs.filter(created_at__month=date.month, created_at__year=date.year)

    total_stake = qs.filter(
        Q(bet__status="PENDING") | Q(bet__status="REDEEMED")
    ).aggregate(Sum("stake"))["stake__sum"]
    total_stake = total_stake if total_stake is not None else 0

    redeemed = qs.filter(bet__status="REDEEMED").aggregate(Sum("win"))["win__sum"]
    redeemed = redeemed if redeemed is not None else 0

    balance = total_stake - redeemed
    data = {"balance": balance, "total_stake": total_stake}
    return data


def get_count(
    model: Model,
    date: datetime = None,
):
    # return counts of objects
    qs = model.objects.all()

    if date is not None:
        qs = qs.filter(created_at__month=date.month, created_at__year=date.year)

    return qs.count()


def get_months_date():
    today = datetime.now().date()
    days_passed = today.day
    this_month_date = today - timedelta(days_passed - 1)
    last_month_date = this_month_date - relativedelta(months=1)
    data = {
        "this_month": this_month_date,
        "last_month": last_month_date,
    }
    return data


def calc_change(this_month, last_month):
    change = int(((this_month - last_month) / 100))
    return change


def get_profit_and_stake(shop: int = None):
    months_date = get_months_date()

    last_month = get_balance(
        date=months_date["last_month"],
        shop=shop,
    )
    this_month = get_balance(
        date=months_date["this_month"],
        shop=shop,
    )
    all_time = get_balance(
        date=None,
        shop=shop,
    )

    profit = {
        "all_time": all_time["balance"],
        "last_month": last_month["balance"],
        "this_month": this_month["balance"],
        "change": calc_change(this_month["balance"], last_month["balance"]),
    }

    stake = {
        "all_time": all_time["total_stake"],
        "last_month": last_month["total_stake"],
        "this_month": this_month["total_stake"],
        "change": calc_change(this_month["total_stake"], last_month["total_stake"]),
    }

    data = {"profit": profit, "stake": stake}
    return data


def get_shops_and_users(shop: int = None):
    months_date = get_months_date()

    last_month_shops = get_count(
        model=Shop,
        date=months_date["last_month"],
    )
    this_month_shops = get_count(
        model=Shop,
        date=months_date["this_month"],
    )
    last_month_users = get_count(
        model=User,
        date=months_date["last_month"],
    )
    this_month_users = get_count(
        model=User,
        date=months_date["this_month"],
    )

    shops = {
        "all_time": get_count(Shop),
        "last_month": last_month_shops,
        "this_month": this_month_shops,
        "change": calc_change(this_month_shops, last_month_shops),
    }

    users = {
        "all_time": get_count(User),
        "last_month": last_month_users,
        "this_month": this_month_users,
        "change": calc_change(this_month_users, last_month_users),
    }

    data = {
        "shops": shops,
        "users": users,
    }
    return data


def get_daily_profit_stake(shop: int = None):
    # get the last 30 days list
    # get a stake dict with date from db
    # get a redeem dict with date from db
    # iterate through days list, calc balance and add it to a list
    today = datetime.now().date()
    last_30_days = [today - timedelta(i) for i in range(30)]
    balance_ls = []
    stake_ls = []

    qs = BetItem.objects.filter(created_at__date__gte=today - timedelta(days=30))

    if shop is not None:
        qs = qs.filter(bet__shop__id=shop)

    stake_qs = (
        qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .values(datedate=F("created_at__date"))
        .annotate(sum=Sum("stake"))
    )

    redeem_qs = (
        qs.filter(bet__status="REDEEMED")
        .values(datedate=F("created_at__date"))
        .annotate(sum=Sum("win"))
    )

    stake_data = {r["datedate"]: r["sum"] for r in stake_qs}
    redeem_data = {r["datedate"]: r["sum"] for r in redeem_qs}

    for i, date in enumerate(last_30_days):
        stake = stake_data.get(date, 0)
        redeem = redeem_data.get(date, 0)
        balance = stake - redeem
        stake_ls.append({str(30 - i): stake})
        balance_ls.append({str(30 - i): balance})

    balance_ls.reverse()
    stake_ls.reverse()
    data = {
        "balance": balance_ls,
        "stake": stake_ls,
    }

    return data


def get_monthly_profit_stake(shop: int = None):
    # get the last 12 months list
    # get a stake dict with date from db
    # get a redeem dict with date from db
    # iterate through months list, calc balance and add it to a list
    today = datetime.now().date()
    today = today - timedelta(today.day - 1)
    last_12_months = [today - relativedelta(months=i) for i in range(12)]
    balance_ls = []
    stake_ls = []

    qs = BetItem.objects.filter(created_at__gte=today - relativedelta(months=12))

    if shop is not None:
        qs = qs.filter(bet__shop__id=shop)

    stake_qs = (
        qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .values(datedate=F("created_at__month"))
        .annotate(sum=Sum("stake"))
    )

    redeem_qs = (
        qs.filter(bet__status="REDEEMED")
        .values(datedate=F("created_at__month"))
        .annotate(sum=Sum("win"))
    )

    stake_data = {r["datedate"]: r["sum"] for r in stake_qs}
    redeem_data = {r["datedate"]: r["sum"] for r in redeem_qs}

    for date in last_12_months:
        stake = stake_data.get(date.month, 0)
        redeem = redeem_data.get(date.month, 0)
        balance = stake - redeem
        stake_ls.append({str(date.strftime("%b")): stake})
        balance_ls.append({str(date.strftime("%b")): balance})

    balance_ls.reverse()
    stake_ls.reverse()
    data = {
        "balance": balance_ls,
        "stake": stake_ls,
    }

    return data


def get_profit_stake_by_region():
    balance_ls = []
    stake_ls = []

    qs = BetItem.objects.all()

    stake_qs = (
        qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .values(rgroup=F("bet__shop__region"))
        .annotate(sum=Sum("stake"))
    )

    redeem_qs = (
        qs.filter(bet__status="REDEEMED")
        .values(rgroup=F("bet__shop__region"))
        .annotate(sum=Sum("win"))
    )

    stake_data = {r["rgroup"]: r["sum"] for r in stake_qs}
    redeem_data = {r["rgroup"]: r["sum"] for r in redeem_qs}

    for region in REGIONS:
        stake = stake_data.get(region, 0)
        redeem = redeem_data.get(region, 0)
        balance = stake - redeem
        stake_ls.append({region: stake})
        balance_ls.append({region: balance})

    data = {
        "balance": balance_ls,
        "stake": stake_ls,
    }

    return data


def get_shops_by_region():
    data = []

    qs = Shop.objects.all().values(rgroup=F("region")).annotate(count=Count("pk"))

    shops_count = {r["rgroup"]: r["count"] for r in qs}

    for region in REGIONS:
        data.append({region: shops_count.get(region, 0)})

    return data


def get_top_shops():
    data = {"this_month": [], "all_time": []}
    init_qs = BetItem.objects.all()

    qs = (
        init_qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .annotate(
            r_win=Case(
                When(
                    bet__status="PENDING",
                    then=Value(Decimal(0)),
                ),
                When(
                    bet__status="REDEEMED",
                    then="win",
                ),
            )
        )
        .values(balance=F("stake") - F("r_win"))
        .values(shop=F("bet__shop__name"))
        .annotate(sum=Sum("balance"))
        .order_by("-sum")[:5]
    )

    for bet in qs:
        data["all_time"].append({"shop": bet["shop"], "sum": bet["sum"]})

    today = datetime.today().date()
    init_qs = init_qs.filter(created_at__month=today.month, created_at__year=today.year)
    qs = (
        init_qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .annotate(
            r_win=Case(
                When(
                    bet__status="PENDING",
                    then=Value(Decimal(0)),
                ),
                When(
                    bet__status="REDEEMED",
                    then="win",
                ),
            )
        )
        .values(balance=F("stake") - F("r_win"))
        .values(shop=F("bet__shop__name"))
        .annotate(sum=Sum("balance"))
        .order_by("-sum")[:5]
    )

    for bet in qs:
        data["this_month"].append({"shop": bet["shop"], "sum": bet["sum"]})

    return data


def get_top_bet_stakes(shop_id: int = None):
    data: dict[str, list[dict]] = {"this_month": [], "all_time": []}
    init_qs = BetItem.objects.all()
    if shop_id is not None:
        init_qs = init_qs.filter(bet__shop__id=shop_id)

    qs = (
        init_qs.values(stake_group=F("stake"))
        .annotate(count=Count("pk"))
        .order_by("-count")[:5]
    )

    for bet in qs:
        data["all_time"].append({"stake": bet["stake_group"], "count": bet["count"]})

    today = datetime.today().date()

    init_qs = init_qs.filter(created_at__month=today.month, created_at__year=today.year)
    qs = (
        init_qs.values(stake_group=F("stake"))
        .annotate(count=Count("pk"))
        .order_by("-count")[:5]
    )
    for bet in qs:
        data["this_month"].append({"stake": bet["stake_group"], "count": bet["count"]})

    return data


def get_top_bet_wins(shop_id: int = None):
    data: dict[str, list[dict]] = {"this_month": [], "all_time": []}
    init_qs = BetItem.objects.filter(win__gt=0)
    if shop_id is not None:
        init_qs = init_qs.filter(bet__shop__id=shop_id)

    qs = (
        init_qs.values(win_group=F("win"))
        .annotate(count=Count("pk"))
        .order_by("-count")[:20]
    )

    for bet in qs:
        data["all_time"].append({"win": bet["win_group"], "count": bet["count"]})

    today = datetime.today().date()

    init_qs = init_qs.filter(created_at__month=today.month, created_at__year=today.year)
    qs = (
        init_qs.values(win_group=F("win"))
        .annotate(count=Count("pk"))
        .order_by("-count")[:20]
    )
    for bet in qs:
        data["this_month"].append({"win": bet["win_group"], "count": bet["count"]})

    return data


def get_hourly_profit_stake(
    shop_id: int, from_time: datetime, to_time: datetime
) -> dict:
    diff = to_time.hour - from_time.hour
    hours = [from_time + timedelta(hours=i) for i in range(diff)]
    win_ls = []
    stake_ls = []

    qs = BetItem.objects.filter(created_at__gte=from_time, created_at__lte=to_time)

    if shop_id is not None:
        qs = qs.filter(bet__shop__id=shop_id)

    stake_qs = (
        qs.filter(Q(bet__status="PENDING") | Q(bet__status="REDEEMED"))
        .values(hour=F("created_at__hour"))
        .annotate(sum=Sum("stake"))
    )

    win_qs = qs.values(hour=F("created_at__hour")).annotate(sum=Sum("win"))

    stake_data = {r["hour"]: r["sum"] for r in stake_qs}
    win_data = {r["hour"]: r["sum"] for r in win_qs}

    for date in hours:
        hour = date.hour
        stake = stake_data.get(hour, 0)
        win = win_data.get(hour, 0)
        date = date + timedelta(hours=3)
        stake_ls.append({date.strftime("%I:%M %p"): stake})
        win_ls.append({date.strftime("%I:%M %p"): win})

    data = {
        "win": win_ls,
        "stake": stake_ls,
    }

    return data
