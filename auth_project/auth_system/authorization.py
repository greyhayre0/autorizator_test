from .models import Permission, UserRole


class AuthorizationSystem:
    @staticmethod
    def has_permission(user, resource_type, action, resource_name=None):
        """
        Проверяет наличие разрешения у пользователя
        """
        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        user_roles = UserRole.objects.filter(user=user).select_related("role")
        role_ids = [ur.role.id for ur in user_roles]

        if resource_name:
            specific_permission = Permission.objects.filter(
                role_id__in=role_ids,
                resource_type__name=resource_type,
                resource__name=resource_name,
                action__in=[action, "all"],
            ).first()

            if specific_permission:
                return specific_permission.access == "allow"

        global_permission = Permission.objects.filter(
            role_id__in=role_ids,
            resource_type__name=resource_type,
            resource__isnull=True,
            action__in=[action, "all"],
        ).first()

        if global_permission:
            return global_permission.access == "allow"

        return False

    @staticmethod
    def get_user_permissions(user):
        """
        Возвращает все разрешения пользователя
        """
        if not user or not user.is_authenticated:
            return []

        user_roles = UserRole.objects.filter(user=user).select_related("role")
        role_ids = [ur.role.id for ur in user_roles]

        permissions = Permission.objects.filter(
            role_id__in=role_ids
            ).select_related(
            "resource_type",
            "resource"
        )

        return permissions
