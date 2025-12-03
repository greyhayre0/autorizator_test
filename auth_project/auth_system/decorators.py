from functools import wraps

from rest_framework import status
from rest_framework.response import Response

from .authorization import AuthorizationSystem


def check_permission(resource_type, action, resource_name=None):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return Response(
                    {"error": "Требуется аутентификация"},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if not AuthorizationSystem.has_permission(
                request.user, resource_type, action, resource_name
            ):
                return Response(
                    {"error": "Доступ запрещен"},
                    status=status.HTTP_403_FORBIDDEN
                )

            return view_func(request, *args, **kwargs)

        return wrapped_view

    return decorator


class PermissionMixin:
    def check_permission(self, resource_type, action, resource_name=None):
        if not self.request.user.is_authenticated:
            return False

        return AuthorizationSystem.has_permission(
            self.request.user, resource_type, action, resource_name
        )
