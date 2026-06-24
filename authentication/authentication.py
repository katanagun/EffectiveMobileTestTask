from rest_framework import authentication, exceptions
from .jwt_utils import decode_jwt
from .models import User

class CustomJWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None

        try:
            auth_type, token = auth_header.split(' ')
            if auth_type.lower() != 'bearer':
                return None
        except ValueError:
            raise exceptions.AuthenticationFailed('Неверный формат заголовка Authorization. Используйте: bearer token')

        payload = decode_jwt(token)
        if payload is None:
            raise exceptions.AuthenticationFailed('Токен недействителен.')

        try:
            user = User.objects.get(id=payload['user_id'])
            if not user.is_active:
                raise exceptions.AuthenticationFailed('Данный аккаунт удален.')
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed('Пользователь не найден.')

        return (user, None)