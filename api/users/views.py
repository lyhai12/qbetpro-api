from django.contrib.auth import get_user_model
from rest_framework import generics

from .serializers import UserSerializer


class CategoryList(generics.ListCreateAPIView):
    queryset = get_user_model().objects.all().order_by("-id")
    serializer_class = UserSerializer


class CategoryDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = get_user_model().objects.all().order_by("-id")
    serializer_class = UserSerializer
