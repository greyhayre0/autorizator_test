from django.contrib.auth import login, logout
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .decorators import check_permission
from .models import Permission, Role, UserRole
from .serializers import (PermissionSerializer, RoleSerializer,
                          UserLoginSerializer, UserProfileSerializer,
                          UserRegistrationSerializer, UserRoleSerializer)


@api_view(["POST"])
def register_view(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            {"message": "Пользователь успешно зарегистрирован",
             "user_id": user.id},
            status=status.HTTP_201_CREATED,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
def login_view(request):
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data["user"]
        login(request, user)

        # Генерируем простой токен (в реальном приложении используйте JWT)
        token = f"user_{user.id}_token"
        user.auth_token = token
        user.save()

        return Response(
            {
                "message": "Успешный вход",
                "token": token,
                "user": UserProfileSerializer(user).data,
            }
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    request.user.auth_token = None
    request.user.save()
    logout(request)
    return Response({"message": "Успешный выход"})


@api_view(["GET", "PUT"])
@permission_classes([IsAuthenticated])
def profile_view(request):
    if request.method == "GET":
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    elif request.method == "PUT":
        serializer = UserProfileSerializer(
            request.user, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def delete_account_view(request):
    request.user.soft_delete()
    logout(request)
    return Response({"message": "Аккаунт успешно удален"})


# Mock бизнес-представления
@api_view(["GET"])
@check_permission("project", "read")
def project_list_view(request):
    """Mock список проектов"""
    projects = [
        {"id": 1, "name": "Проект А", "description": "Важный проект"},
        {"id": 2, "name": "Проект Б", "description": "Секретный проект"},
    ]
    return Response(projects)


@api_view(["GET"])
@check_permission("project", "read", "secret_project")
def secret_project_view(request):
    """Mock секретный проект"""
    return Response(
        {"id": 99, "name": "Секретный проект",
         "description": "Очень секретные данные"}
    )


@api_view(["GET"])
@check_permission("report", "read")
def report_list_view(request):
    """Mock список отчетов"""
    reports = [
        {"id": 1, "name": "Отчет за январь", "type": "финансовый"},
        {"id": 2, "name": "Отчет за февраль", "type": "технический"},
    ]
    return Response(reports)


# Административные представления
class RoleListView(generics.ListCreateAPIView):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdminUser]


class RoleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdminUser]


class PermissionListView(generics.ListCreateAPIView):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAdminUser]


class UserRoleListView(generics.ListCreateAPIView):
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        user_id = self.request.query_params.get("user_id")
        if user_id:
            return UserRole.objects.filter(user_id=user_id)
        return UserRole.objects.all()
