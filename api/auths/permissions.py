from rest_framework import permissions

from .models import Permission


class IsOwnSelve(permissions.BasePermission):
    message = "Access Denied: can't perform actions on other user data"

    def has_object_permission(self, request, view, obj):
        return bool(obj.id == request.user.id)


class IsOwner(permissions.BasePermission):
    message = "Access Denied: Owner user only"

    def has_object_permission(self, request, view, obj):
        return bool(obj.owner == request.user.id)


class IsAuthenticated(permissions.BasePermission):
    message = "Access Denied: Authenticated Users Only"

    def has_permission(self, request, view):
        return request.user.is_authenticated


class IsAnonymous(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_anonymous


class IsShopUser(permissions.BasePermission):
    message = "Access Denied: Shop Users Only"

    def has_permission(self, request, view):
        return request.user.shop is not None


class IsAuthorized(permissions.BasePermission):
    message = "Access Denied: You are not authorized to access this resource."

    def __init__(self, module, *args, **kwrags) -> None:
        self.module = module
        super().__init__(*args, **kwrags)

    @classmethod
    def with_module(cls, module):
        def create_class(*args, **kwargs):
            return cls(module, *args, **kwargs)

        return create_class

    def has_permission(self, request, view):
        # check if the user is authenticated
        user = request.user
        if not user.is_authenticated:
            self.message = "Access Denied: Authenticated Users Only"
            return False

        # check permission based on request type
        method_perm = {
            "GET": "read",
            "POST": "create",
            "PUT": "update",
            "PATCH": "update",
            "DELETE": "delete",
        }

        # get the role, check if role and module rel exist
        # if it does return the method_perm
        role = user.role
        rm = Permission.objects.filter(role=role, module=self.module).first()
        if not rm:
            return False
        return getattr(rm, method_perm[request.method])
