from rest_framework import permissions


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
