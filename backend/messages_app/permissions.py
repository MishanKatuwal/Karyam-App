from rest_framework import permissions

class IsConversationParticipant(permissions.BasePermission):
    """
    Custom permission to only allow participants of a conversation to view or edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Check if user is either the client or the freelancer in the conversation
        return obj.client == request.user or obj.freelancer == request.user

class IsMessageSender(permissions.BasePermission):
    """
    Custom permission to only allow the sender of a message to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to conversation participants
        if request.method in permissions.SAFE_METHODS:
            return obj.conversation.client == request.user or obj.conversation.freelancer == request.user
        
        # Write permissions are only allowed to the message sender
        return obj.sender == request.user