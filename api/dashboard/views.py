from auths.modules import Modules
from auths.permissions import IsAuthorized
from rest_framework import generics, status
from rest_framework.response import Response

from .utils import (
    get_daily_profit_stake,
    get_monthly_profit_stake,
    get_profit_and_stake,
    get_profit_by_region,
    get_shops_and_users,
)


class Dashboard(generics.RetrieveAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.DASHBOARD.value)]

    def get(self, request, *args, **kwargs):
        profit_and_stake = get_profit_and_stake()
        shops_and_users = get_shops_and_users()
        daily_profit_stake = get_daily_profit_stake()
        monthly_profit_stake = get_monthly_profit_stake()
        data = {
            "profit": profit_and_stake["profit"],
            "shops": shops_and_users["shops"],
            "users": shops_and_users["users"],
            "stakes": profit_and_stake["stakes"],
            "monthly": {
                "profits": monthly_profit_stake["balance"],
                "stakes": monthly_profit_stake["stake"],
            },
            "daily": {
                "profits": daily_profit_stake["balance"],
                "stakes": daily_profit_stake["stake"],
            },
            "region": {
                "profit": get_profit_by_region(),
                "shops": get_profit_by_region(),
                "users": get_profit_by_region(),
                "stakes": get_profit_by_region(),
            },
        }
        return Response(
            data=data,
            status=status.HTTP_200_OK,
        )
