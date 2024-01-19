from auths.modules import Modules
from auths.permissions import IsAuthorized
from rest_framework import generics, status
from rest_framework.response import Response

from .utils import get_daily_revenue, get_monthly_revenue


class Dashboard(generics.RetrieveAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.DASHBOARD.value)]

    def get(self, request, *args, **kwargs):
        shops_location = {
            "addis_ababa": 2,
            "hawassa": 10,
        }

        data = {
            "profit": {
                "all_time": 200000.0,
                "last_month": 50000,
                "this_month": 70000,
                "change": 0.2,
            },
            "shops": {
                "all_time": 100.0,
                "last_month": 110,
                "this_month": 150,
                "change": -0.1,
            },
            "users": {
                "all_time": 300.0,
                "last_month": 200,
                "this_month": 150,
                "change": -0.5,
            },
            "monthly_revenue": get_monthly_revenue(),
            "daily_revenue": get_daily_revenue(),
            "shops_location": shops_location,
        }
        return Response(
            data=data,
            status=status.HTTP_200_OK,
        )
