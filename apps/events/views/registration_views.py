
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAdminUser

from apps.events.serializers.registration_serializers import (
    RegistrationCreateSerializer,
    RegistrationListSerializer
)

from apps.events.models import Registration
from common.pagination import StandardPagination

@extend_schema(tags=["Registrations"])
class RegistrationCreateView(generics.CreateAPIView):
    serializer_class = RegistrationCreateSerializer
    permission_classes = [AllowAny]


@extend_schema(tags=["Registrations"])
class RegistrationListView(generics.ListAPIView):
    queryset = Registration.objects.select_related(
        "event",
        "user",
    ).all()
    serializer_class = RegistrationListSerializer
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]


@extend_schema(tags=["Registrations"])
class RegistrationDeleteView(generics.DestroyAPIView):
    queryset = Registration.objects.all()
    permission_classes = [IsAdminUser]
