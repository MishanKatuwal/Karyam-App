from rest_framework import permissions

class IsFreelancerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow freelancers to create bids.
    """
    def has_permission(self, request, view):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to freelancers
        return request.user.is_authenticated and request.user.user_type == 'freelancer'

class IsBidOwnerOrJobOwner(permissions.BasePermission):
    """
    Custom permission to only allow bid owner (freelancer) or job owner (client) to view bid details.
    """
    def has_object_permission(self, request, view, obj):
        # Check if user is the freelancer who created the bid
        if obj.freelancer == request.user:
            return True
        
        # Check if user is the client who owns the job
        if obj.job.client == request.user:
            return True
        
        return False

class CanAcceptBid(permissions.BasePermission):
    """
    Custom permission to only allow job owner (client) to accept bids.
    """
    def has_object_permission(self, request, view, obj):
        # Only job owner can accept bids
        return obj.job.client == request.user