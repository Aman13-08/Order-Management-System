from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserRegisterSerializer, UserProfileSerializer

class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ - Open for everyone to join as Customer"""
    permission_classes = [AllowAny]
    serializer_class = UserRegisterSerializer

class UserProfileView(generics.RetrieveAPIView):
    """GET /api/me/ - Returns the currently logged in user context"""
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user

class LogoutView(APIView):
    """POST /api/auth/logout/ - Invalidates and blacklists the refresh token"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response({"detail": "Refresh token missing hai bhai!"}, status=status.HTTP_400_BAD_REQUEST)
            
            token = RefreshToken(refresh_token)
            token.blacklist() #  Token is now useless, security threat closed.
            return Response({"detail": "Successfully logged out. Token blacklisted!"}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({"detail": "Invalid token ya token already blacklisted."}, status=status.HTTP_400_BAD_REQUEST)