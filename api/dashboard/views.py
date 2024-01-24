from auths.modules import Modules
from auths.permissions import IsAuthorized
from rest_framework import generics, status
from rest_framework.response import Response

from .utils import (
    get_daily_profit_stake,
    get_monthly_profit_stake,
    get_profit_and_stake,
    get_profit_stake_by_region,
    get_shops_and_users,
    get_shops_by_region,
    get_top_shops,
)


class Dashboard(generics.RetrieveAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.DASHBOARD.value)]

    def get(self, request, *args, **kwargs):
        profit_and_stake = get_profit_and_stake()
        shops_and_users = get_shops_and_users()
        daily_profit_stake = get_daily_profit_stake()
        monthly_profit_stake = get_monthly_profit_stake()
        profit_stake_by_region = get_profit_stake_by_region()

        data = {
            "profit": profit_and_stake["profit"],
            "stake": profit_and_stake["stake"],
            "shops": shops_and_users["shops"],
            "users": shops_and_users["users"],
            "monthly": {
                "profit": monthly_profit_stake["balance"],
                "stake": monthly_profit_stake["stake"],
            },
            "daily": {
                "profit": daily_profit_stake["balance"],
                "stake": daily_profit_stake["stake"],
            },
            "region": {
                "profit": profit_stake_by_region["balance"],
                "stake": profit_stake_by_region["stake"],
                "shops": get_shops_by_region(),
            },
            "top_shops": get_top_shops(limit=5),
        }
        return Response(
            data=data,
            status=status.HTTP_200_OK,
        )
