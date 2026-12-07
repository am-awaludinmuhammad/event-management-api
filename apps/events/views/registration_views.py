
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.events.serializers.registration_serializers import (
    RegistrationCreateSerializer,
)


@extend_schema(tags=["Registrations"])
class RegistrationCreateView(generics.CreateAPIView):
    serializer_class = RegistrationCreateSerializer
    permission_classes = [AllowAny]
