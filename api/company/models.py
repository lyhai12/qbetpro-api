import os
from uuid import uuid4

from django.db import models


def logo_path(instance, filename):
    return "/".join(["company/logo", f"{str(uuid4())}{os.path.splitext(filename)[1]}"])


class Company(models.Model):
    name = models.CharField(max_length=25, null=False, blank=False, unique=True)
    logo = models.ImageField(null=True, upload_to=logo_path)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
