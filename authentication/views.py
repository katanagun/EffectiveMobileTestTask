from rest_framework import generics, status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from .jwt_utils import generate_jwt
from .serializers import RegisterSerializer, UserProfileSerializer, LoginSerializer, PermissionSerializer
from .models import User, Permission
from .permissions import HasResourcePermission

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer

class ProfileView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user = authenticate(request, username=email, password=password)

        if user is not None:
            if not user.is_active:
                return Response({"detail": "Аккаунт деактивирован."}, status=status.HTTP_400_BAD_REQUEST)

            token = generate_jwt(user.id)
            return Response({"access": token}, status=status.HTTP_200_OK)

        return Response({"detail": "Неверные учетные данные."}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        return Response({"detail": "Вы успешно вышли из системы."}, status=status.HTTP_200_OK)

class TestDocumentView(APIView):
    permission_classes = [HasResourcePermission]
    resource_code = 'documents'

    def get(self, request):
        return Response({
            "detail": f"{request.user.first_name}, доступ на чтение документов разрешен.",
            "data": [
                {"id": 1, "title": "Первый документ", "author": "Иван"},
                {"id": 2, "title": "Второй документ", "author": "Алексей"}]
        }, status=status.HTTP_200_OK)

    def post(self, request):
        return Response({
            "detail": f"{request.user.first_name}, доступ на создание документов разрешен.",
        }, status=status.HTTP_201_CREATED)

class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.roles.filter(name='admin').exists()


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAdminRole]