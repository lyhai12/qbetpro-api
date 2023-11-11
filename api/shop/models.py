from django.db import models


class Shop(models.Model):
    name = models.CharField(null=False, blank=True)
    min_stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    max_stake = models.DecimalField(
        blank=False, null=False, decimal_places=2, max_digits=10
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
