from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Use on detail views with an object whose owner is stored as `user`."""

    def has_object_permission(self, request, view, obj):
        return bool(request.user.is_authenticated and getattr(obj, "user_id", None) == request.user.pk)
