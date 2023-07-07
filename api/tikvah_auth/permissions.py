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


class IsAdmin(permissions.BasePermission):
    message = "Access Denied: Admin Only"

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and "admin" in request.user.role
        )


class IsPhysician(permissions.BasePermission):
    message = "Access Denied: Physician Only"

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and "physician" in request.user.role
        )


class IsCustomerService(permissions.BasePermission):
    message = "Access Denied: Customer Service Only"

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and "customerservice" in request.user.role
        )


class IsPatient(permissions.BasePermission):
    message = "Access Denied: Patient Only"

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and "patient" in request.user.role
        )
