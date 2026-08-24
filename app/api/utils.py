from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.user_type == "Student")


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.user_type == "Admin")
