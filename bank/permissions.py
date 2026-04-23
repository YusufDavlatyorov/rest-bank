from rest_framework import permissions

class IsAdminOrReadOnly(permissions.BasePermission):

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.role == 'ADMIN')

class IsAccountOwner(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'user'):
            return obj.user == request.user
        if hasattr(obj, 'account'):
            return obj.account.user == request.user
        return False

class IsTransactionParticipant(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        user_account = request.user.account
        return obj.sender == user_account or obj.receiver == user_account
