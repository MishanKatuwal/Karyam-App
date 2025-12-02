from rest_framework import permissions

class CanCreateReview(permissions.BasePermission):
    """
    Custom permission to only allow job participants to create reviews.
    """
    def has_permission(self, request, view):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to authenticated users
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Only the reviewer can edit their review
        return obj.reviewer == request.user

class IsReviewOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of a review to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the review owner
        return obj.reviewer == request.user