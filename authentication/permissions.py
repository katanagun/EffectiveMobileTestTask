from rest_framework.permissions import BasePermission
from .models import Permission

class HasResourcePermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        resource_code = getattr(view, 'resource_code', None)
        if not resource_code:
            return False

        method_to_action = {
            'GET': 'read',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete'
        }

        action_code = method_to_action.get(request.method)
        if not action_code:
            return False

        return Permission.objects.filter(
            role__users=request.user,
            resource__code=resource_code,
            action__code=action_code
        ).exists()
