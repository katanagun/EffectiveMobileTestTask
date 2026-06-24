from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RegisterView, ProfileView, LoginView, LogoutView, TestDocumentView, PermissionViewSet

router = DefaultRouter()
router.register(r'permissions', PermissionViewSet, basename='permission')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('test-docs/', TestDocumentView.as_view(), name='test-docs'),
    path('', include(router.urls)),
]
