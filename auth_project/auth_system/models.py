from django.contrib.auth.models import (AbstractBaseUser, BaseUserManager,
                                        PermissionsMixin)
from django.db import models
from django.utils import timezone


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    middle_name = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    def soft_delete(self):
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save()


class ResourceType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Resource(models.Model):
    name = models.CharField(max_length=100)
    resource_type = models.ForeignKey(ResourceType, on_delete=models.CASCADE)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["name", "resource_type"]

    def __str__(self):
        return f"{self.name} ({self.resource_type})"


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Permission(models.Model):
    ACTION_CHOICES = [
        ("read", "Чтение"),
        ("write", "Запись"),
        ("delete", "Удаление"),
        ("all", "Все действия"),
    ]

    ACCESS_CHOICES = [
        ("allow", "Разрешить"),
        ("deny", "Запретить"),
    ]

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="permissions"
        )
    resource_type = models.ForeignKey(ResourceType, on_delete=models.CASCADE)
    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    action = models.CharField(
        max_length=10,
        choices=ACTION_CHOICES
        )
    access = models.CharField(max_length=5,
                              choices=ACCESS_CHOICES,
                              default="allow"
                              )

    class Meta:
        unique_together = ["role", "resource_type", "resource", "action"]


class UserRole(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="user_roles"
        )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE
        )
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "role"]
