from rest_framework import permissions

class IsClientOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow clients to create payments.
    """
    def has_permission(self, request, view):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to clients
        return request.user.is_authenticated and request.user.user_type == 'client'

class IsPaymentParticipant(permissions.BasePermission):
    """
    Custom permission to only allow payment participants to view payment details.
    """
    def has_object_permission(self, request, view, obj):
        # Check if user is either the client or the freelancer in the payment
        return obj.client == request.user or obj.freelancer == request.user

class IsWithdrawalOwner(permissions.BasePermission):
    """
    Custom permission to only allow withdrawal owner to view or edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Only the owner can view or edit their withdrawal
        return obj.user == request.user