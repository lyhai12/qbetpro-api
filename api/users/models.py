from django.contrib.auth.models import AbstractUser
from django.db import models
from shop.models import Shop


class Role(models.Model):
    name = models.CharField(max_length=20, unique=True, null=False, blank=False)
    is_immutable = models.BooleanField(default=False, null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class User(AbstractUser):
    phone = models.CharField(max_length=20, null=False, blank=True)
    role = models.ForeignKey(
        to=Role, related_name="users", on_delete=models.PROTECT, blank=False, null=False
    )
    shop = models.ForeignKey(
        to=Shop, related_name="users", on_delete=models.CASCADE, blank=False, null=True
    )
    password_changed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} "
