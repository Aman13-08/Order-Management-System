from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.users.views import RegisterView, LogoutView, UserProfileView

# Auth Endpoints Layout Mapping
auth_urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='auth_register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_login'), # Token login views linked safely
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'), # Token refresh views linked safely
    path('auth/logout/', LogoutView.as_view(), name='token_logout'),
    path('me/', UserProfileView.as_view(), name='user_me'),
]

# Global System URL Router Hub
urlpatterns = [
    path('admin/', admin.site.urls), # System admin registry panel
    
    # Prefix api/ route paths
    path('api/', include(auth_urlpatterns)),
    path('api/', include('apps.orders.urls')), 
    path('api/', include('apps.inventory.urls')),
    path('api/', include('apps.allocation.urls')), # Allocation FIFO system bindings
]