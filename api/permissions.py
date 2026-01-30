from rest_framework.permissions import BasePermission

from api.models import DONE, Event

class IsOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsRegistered(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.status==DONE
    

class IsEventOwner(BasePermission):
    message = "You must be the owner of this event."

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.event.user == request.user


class IsBookingOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and obj.user == request.user)
