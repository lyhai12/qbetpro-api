from django.contrib.auth.models import AbstractUser
from django.db import models

ROLE_CHOICES = (("admin", "admin"), ("reporter", "reporter"))
GENDER_CHOICES = (("male", "male"), ("female", "female"))


class User(AbstractUser):
    phone = models.CharField(max_length=20)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES)
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["updated_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} "
