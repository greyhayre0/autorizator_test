from auth_system.models import (
    Permission,
    Resource,
    ResourceType,
    Role,
    User,
    UserRole
)
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Заполняет базу тестовыми данными"

    def handle(self, *args, **options):
        project_type, _ = ResourceType.objects.get_or_create(
            name="project",
            description="Проекты"
        )
        report_type, _ = ResourceType.objects.get_or_create(
            name="report",
            description="Отчеты"
        )
        user_type, _ = ResourceType.objects.get_or_create(
            name="user",
            description="Пользователи"
        )

        secret_project, _ = Resource.objects.get_or_create(
            name="secret_project",
            resource_type=project_type,
            description="Секретный проект",
        )

        admin_role, _ = Role.objects.get_or_create(
            name="admin",
            description="Администратор"
        )
        user_role, _ = Role.objects.get_or_create(
            name="user",
            description="Обычный пользователь",
            is_default=True
        )
        manager_role, _ = Role.objects.get_or_create(
            name="manager",
            description="Менеджер"
        )

        Permission.objects.get_or_create(
            role=admin_role,
            resource_type=project_type,
            action="all",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=admin_role,
            resource_type=report_type,
            action="all",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=admin_role,
            resource_type=user_type,
            action="all",
            access="allow"
        )

        Permission.objects.get_or_create(
            role=manager_role,
            resource_type=project_type,
            action="read",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=manager_role,
            resource_type=project_type,
            action="write",
            access="allow",
        )
        Permission.objects.get_or_create(
            role=manager_role,
            resource_type=report_type,
            action="read",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=manager_role,
            resource_type=report_type,
            action="write",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=manager_role,
            resource_type=project_type,
            resource=secret_project,
            action="read",
            access="allow",
        )

        Permission.objects.get_or_create(
            role=user_role,
            resource_type=project_type,
            action="read",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=user_role,
            resource_type=report_type,
            action="read",
            access="allow"
        )
        Permission.objects.get_or_create(
            role=user_role,
            resource_type=project_type,
            resource=secret_project,
            action="read",
            access="deny",
        )

        admin_user, created = User.objects.get_or_create(
            email="admin@example.com",
            defaults={
                "first_name": "Admin",
                "last_name": "System",
                "is_staff": True
                },
        )
        if created:
            admin_user.set_password("admin123")
            admin_user.save()
            UserRole.objects.get_or_create(user=admin_user, role=admin_role)

        self.stdout.write(
            self.style.SUCCESS("Тестовые данные успешно созданы")
            )
