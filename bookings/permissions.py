
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsProviderOwnerOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        return (
            request.user.is_authenticated
            and hasattr(request.user, "profile")
            and request.user.profile.role == "provider"
        )

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        return obj.provider == request.user


class IsAppointmentParticipant(BasePermission):

    def has_object_permission(self, request, view, obj):

        return (
            obj.customer == request.user
            or obj.service.provider == request.user
        )
