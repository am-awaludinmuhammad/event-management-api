from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.auth.serializers import UserProfileSerializer

from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


@extend_schema(tags=["Auth"])
class LoginView(TokenObtainPairView):
    pass


@extend_schema(tags=["Auth"])
class RefreshTokenView(TokenRefreshView):
    pass

@extend_schema(tags=["Auth"])
class MeView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user