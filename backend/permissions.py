from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    """Allow access only to users with STUDENT role."""
    message = 'Access denied. Student role required.'

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == 'STUDENT'
        )


class IsWarden(BasePermission):
    """Allow access only to users with WARDEN role."""
    message = 'Access denied. Warden role required.'

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == 'WARDEN'
        )


class IsSecurity(BasePermission):
    """Allow access only to users with SECURITY role."""
    message = 'Access denied. Security role required.'

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == 'SECURITY'
        )


class IsStudentOrWarden(BasePermission):
    """Allow access to STUDENT or WARDEN roles."""
    message = 'Access denied. Student or Warden role required.'

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role in ('STUDENT', 'WARDEN')
        )
