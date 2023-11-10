from common.helpers import dj_file_path
from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=25, null=False, blank=False, unique=True)
    logo = models.ImageField(null=True, upload_to=dj_file_path("company/logo"))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
