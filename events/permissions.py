from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import RSVP

class IsOrganizerOrReadOnly(BasePermission):
    # Allow read-only access for everyone
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
    #Only the organizer of the event can edit or delete it.
        return obj.organizer == request.user
    
class IsInvitedToPrivateEvent(BasePermission):
    def has_object_permission(self, request, view, obj):
        # Public events are accessible by anyone
        if obj.is_public:
            return True
        # If private event, only organizer or invited users can access
        if request.user == obj.organizer:
            return True
        return obj.invited_users.filter(id=request.user.id).exists()
