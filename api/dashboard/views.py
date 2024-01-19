from auths.modules import Modules
from auths.permissions import IsAuthorized
from rest_framework import generics, status
from rest_framework.response import Response


class Dashboard(generics.RetrieveAPIView):
    permission_classes = [IsAuthorized.with_module(Modules.DASHBOARD.value)]

    def get(self, request, *args, **kwargs):
        daily_balance = {
            "0": 100,
            "-1": 100,
            "-2": 100,
            "-3": 100,
            "-4": 100,
        }

        monthly_balance = {
            "jan": 150000,
            "dec": 90000,
            "nov": 50000,
            "oct": 50000,
            "sep": 40000,
            "aug": 20000,
        }

        shops_location = {
            "addis_ababa": 2,
            "hawassa": 10,
        }

        data = {
            "balance": {
                "all_time": 500.0,
                "last_month": 200,
                "this_month": 150,
                "change": 0.2,
            },
            "shops": {
                "all_time": 500.0,
                "last_month": 200,
                "this_month": 150,
                "change": -0.1,
            },
            "users": {
                "all_time": 500.0,
                "last_month": 200,
                "this_month": 150,
                "change": -0.5,
            },
            "monthly_balance": monthly_balance,
            "daily_balance": daily_balance,
            "shops_location": shops_location,
        }
        return Response(
            data=data,
            status=status.HTTP_200_OK,
        )
