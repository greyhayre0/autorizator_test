from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import User, Role, Permission, ResourceType, Resource, UserRole
from .authorization import AuthorizationSystem

User = get_user_model()


class UserModelTests(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Jak',
            last_name='Fresko'
        )
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('testpass123'))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)

    def test_create_superuser(self):
        admin_user = User.objects.create_superuser(
            email='admin@example.com',
            password='adminpass123'
        )
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)

    def test_soft_delete(self):
        user = User.objects.create_user(
            email='delete@example.com',
            password='testpass123'
        )
        self.assertTrue(user.is_active)

        user.soft_delete()
        self.assertFalse(user.is_active)
        self.assertIsNotNone(user.deleted_at)


class RolePermissionModelTests(TestCase):
    def setUp(self):
        self.role = Role.objects.create(
            name='manager',
            description='Менеджер'
            )
        self.resource_type = ResourceType.objects.create(
            name='document',
            description='Документы'
            )

    def test_create_permission(self):
        permission = Permission.objects.create(
            role=self.role,
            resource_type=self.resource_type,
            action='write',
            access='allow'
        )
        self.assertEqual(permission.role.name, 'manager')
        self.assertEqual(permission.action, 'write')

    def test_user_role_assignment(self):
        user = User.objects.create_user(
            email='manager@example.com',
            password='testpass123'
        )
        user_role = UserRole.objects.create(user=user, role=self.role)
        self.assertEqual(user_role.user.email, 'manager@example.com')
        self.assertEqual(user_role.role.name, 'manager')


class AuthenticationTests(APITestCase):
    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'Jak',
            'last_name': 'Fresko'
        }
        self.login_data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }

    def test_user_registration(self):
        url = reverse('register')
        response = self.client.post(url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)

    def test_user_registration_password_mismatch(self):
        data = self.user_data.copy()
        data['password_confirm'] = 'differentpassword'
        url = reverse('register')
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_login(self):
        User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Jak',
            last_name='Fresko'
        )
        url = reverse('login')
        response = self.client.post(url, self.login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_user_logout(self):
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=user)
        url = reverse('logout')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class AuthorizationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@example.com',
            password='testpass123'
        )
        self.admin_user = User.objects.create_superuser(
            email='admin@example.com',
            password='adminpass123'
        )

        self.project_type = ResourceType.objects.create(
            name='project',
            description='Проекты'
            )
        self.user_role = Role.objects.create(
            name='user',
            description='Обычный пользователь',
            is_default=True
            )
        self.admin_role = Role.objects.create(
            name='admin',
            description='Администратор'
            )

        Permission.objects.create(
            role=self.user_role,
            resource_type=self.project_type,
            action='read',
            access='allow'
        )
        Permission.objects.create(
            role=self.admin_role,
            resource_type=self.project_type,
            action='all',
            access='allow'
        )

        UserRole.objects.create(user=self.user, role=self.user_role)
        UserRole.objects.create(user=self.admin_user, role=self.admin_role)

    def test_user_has_permission(self):
        has_perm = AuthorizationSystem.has_permission(self.user,
                                                      'project',
                                                      'read')
        self.assertTrue(has_perm)

        has_perm = AuthorizationSystem.has_permission(self.user,
                                                      'project',
                                                      'delete')
        self.assertFalse(has_perm)

        has_perm = AuthorizationSystem.has_permission(self.admin_user,
                                                      'project',
                                                      'delete')
        self.assertTrue(has_perm)

    def test_unauthorized_access(self):
        url = reverse('project-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authorized_access(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('project-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ProfileTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='profile@example.com',
            password='testpass123',
            first_name='Jak',
            last_name='Fresko'
        )
        self.client.force_authenticate(user=self.user)

    def test_get_profile(self):
        url = reverse('profile')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'profile@example.com')
        self.assertEqual(response.data['first_name'], 'Jak')

    def test_update_profile(self):
        url = reverse('profile')
        data = {'first_name': 'Jane', 'last_name': 'Smith'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Jane')


class MockBusinessViewsTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )

        project_type = ResourceType.objects.create(
            name='project',
            description='Проекты'
            )
        report_type = ResourceType.objects.create(
            name='report',
            description='Отчеты'
            )
        user_role = Role.objects.create(
            name='user',
            description='Обычный пользователь',
            is_default=True
            )

        Permission.objects.create(
            role=user_role,
            resource_type=project_type,
            action='read',
            access='allow'
        )
        Permission.objects.create(
            role=user_role,
            resource_type=report_type,
            action='read',
            access='allow'
        )

        UserRole.objects.create(user=self.user, role=user_role)

    def test_project_list_access(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('project-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)

    def test_report_list_access(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('report-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)


class APIEndpointTests(APITestCase):
    def test_registration_endpoint(self):
        url = reverse('register')
        data = {
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'password_confirm': 'newpass123',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 201)

    def test_login_endpoint(self):
        User.objects.create_user(
            email='login@example.com',
            password='loginpass123'
        )
        url = reverse('login')
        data = {
            'email': 'login@example.com',
            'password': 'loginpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)


class AccountDeletionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='delete@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_account_deletion(self):
        url = reverse('delete-account')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)


class AuthorizationSystemTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='auth@example.com',
            password='testpass123'
        )
        self.role = Role.objects.create(
            name='tester',
            description='Тестер'
            )
        self.resource_type = ResourceType.objects.create(
            name='test',
            description='Тесты'
            )
        self.resource = Resource.objects.create(
            name='specific_test',
            resource_type=self.resource_type,
            description='Конкретный тест'
        )

        UserRole.objects.create(user=self.user, role=self.role)

    def test_global_permission(self):
        Permission.objects.create(
            role=self.role,
            resource_type=self.resource_type,
            action='read',
            access='allow'
        )
        has_perm = AuthorizationSystem.has_permission(self.user,
                                                      'test',
                                                      'read')
        self.assertTrue(has_perm)

    def test_specific_resource_permission(self):
        Permission.objects.create(
            role=self.role,
            resource_type=self.resource_type,
            resource=self.resource,
            action='write',
            access='allow'
        )
        has_perm = AuthorizationSystem.has_permission(self.user,
                                                      'test',
                                                      'write',
                                                      'specific_test')
        self.assertTrue(has_perm)

    def test_denied_permission(self):
        Permission.objects.create(
            role=self.role,
            resource_type=self.resource_type,
            action='delete',
            access='deny'
        )
        has_perm = AuthorizationSystem.has_permission(self.user,
                                                      'test',
                                                      'delete')
        self.assertFalse(has_perm)
