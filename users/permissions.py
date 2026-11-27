from rest_framework.permissions import BasePermission
from users.models import User

class IsAdminOrManager(BasePermission):
    """
    Custom permission allowing full access only to ADMIN or MANAGER roles.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.role in [User.Role.ADMIN, User.Role.MANAGER]
        )