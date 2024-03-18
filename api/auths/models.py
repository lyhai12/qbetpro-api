from django.conf import settings
from django.db import models
from rest_framework.authtoken.models import Token as AuthToken
from users.models import Role


class Token(AuthToken):
    key = models.CharField(max_length=40, db_index=True, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="auth_token",
        on_delete=models.CASCADE,
    )

    def __str__(self):
        return f"Token: User: {self.user.username}"


class Permission(models.Model):
    role = models.ForeignKey(
        to=Role, related_name="role_modules", on_delete=models.CASCADE
    )
    module = models.CharField(
        max_length=20,
        null=False,
        blank=False,
    )
    is_immutable = models.BooleanField(default=False, null=False, blank=False)
    read = models.BooleanField(default=False, null=False, blank=False)
    create = models.BooleanField(default=False, null=False, blank=False)
    update = models.BooleanField(default=False, null=False, blank=False)
    delete = models.BooleanField(default=False, null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["role", "module"], name="unique_role_module"
            ),
        ]
