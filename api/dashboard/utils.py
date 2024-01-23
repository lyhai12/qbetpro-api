from datetime import datetime, time, timedelta

from bet.models import BetItem
from dateutil.relativedelta import relativedelta
from django.db.models import F, Model, Q, Sum
from shop.models import Shop
from users.models import User


def get_balance(
    start_date: datetime = None, end_date: datetime = None, shop: int = None
):
    # return balance based on time filter
    qs = BetItem.objects.all()

    if shop is not None:
        qs = qs.filter(bet__shop__id=shop)

    if start_date is not None and end_date is not None:
        qs = qs.filter(created_at__lte=end_date, created_at__gte=start_date)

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
    start_date: datetime = None,
    end_date: datetime = None,
):
    # return counts of objects
    qs = model.objects.all()

    if start_date is not None and end_date is not None:
        qs = qs.filter(created_at__lte=end_date, created_at__gte=start_date)

    return qs.count()


def get_this_month():
    today = datetime.now().date()
    days_passed = today.day
    start_date = today - timedelta(days_passed)
    end_date = today + timedelta(1)
    data = {"start_date": start_date, "end_date": end_date}
    return data


def get_last_month():
    today = datetime.now().date()
    days_passed = today.day
    end_date = today - timedelta(29)
    start_date = end_date - timedelta(days_passed + 1)
    data = {"start_date": start_date, "end_date": end_date}
    return data


def calc_change(this_month, last_month):
    change = int(((this_month - last_month) / 100))
    return change


def get_profit_and_stake(shop: int = None):
    last_month_dates = get_last_month()
    this_month_dates = get_this_month()

    last_month = get_balance(
        start_date=last_month_dates["start_date"],
        end_date=last_month_dates["end_date"],
        shop=shop,
    )
    this_month = get_balance(
        start_date=this_month_dates["start_date"],
        end_date=this_month_dates["end_date"],
        shop=shop,
    )

    profit = {
        "all_time": get_balance()["balance"],
        "last_month": last_month["balance"],
        "this_month": this_month["balance"],
        "change": calc_change(this_month["balance"], last_month["balance"]),
    }

    stakes = {
        "all_time": get_balance()["total_stake"],
        "last_month": last_month["total_stake"],
        "this_month": this_month["total_stake"],
        "change": calc_change(this_month["total_stake"], last_month["total_stake"]),
    }

    data = {"profit": profit, "stakes": stakes}
    return data


def get_shops_and_users(shop: int = None):
    last_month_dates = get_last_month()
    this_month_dates = get_this_month()

    last_month_shops = get_count(
        model=Shop,
        start_date=last_month_dates["start_date"],
        end_date=last_month_dates["end_date"],
    )
    this_month_shops = get_count(
        model=Shop,
        start_date=this_month_dates["start_date"],
        end_date=this_month_dates["end_date"],
    )
    last_month_users = get_count(
        model=User,
        start_date=last_month_dates["start_date"],
        end_date=last_month_dates["end_date"],
    )
    this_month_users = get_count(
        model=User,
        start_date=this_month_dates["start_date"],
        end_date=this_month_dates["end_date"],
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
        .annotate(sum=Sum("stake"))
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
        .annotate(sum=Sum("stake"))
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


def get_profit_by_region():
    data = [
        {"1": 200},
        {"2": 175},
        {"3": 125},
        {"4": 250},
        {"5": 500},
        {"today": 400},
    ]
    return data
