from rest_framework import authentication, exceptions

from .models import User


class CustomTokenAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        token = request.META.get("HTTP_AUTHORIZATION")

        if not token:
            return None

        try:
            if token.startswith("Token "):
                token = token[6:]

            user = User.objects.filter(
                auth_token=token,
                is_active=True
                ).first()
            if not user:
                raise exceptions.AuthenticationFailed("Неверный токен")

        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed("Пользователь не найден")

        return (user, None)
