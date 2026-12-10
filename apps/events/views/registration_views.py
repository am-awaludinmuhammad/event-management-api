
from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics
from rest_framework.exceptions import ValidationError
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


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(
                "event",
                int,
                description="Filter by event id.",
            ),
            OpenApiParameter(
                "page",
                int,
                description="Page number (starts at 1).",
            ),
            OpenApiParameter(
                "page_size",
                int,
                description="Items per page (default 10, max 100).",
            ),
        ],
    )
)
@extend_schema(tags=["Registrations"])
class RegistrationListView(generics.ListAPIView):
    queryset = Registration.objects.select_related(
        "event",
        "user",
    ).all()
    serializer_class = RegistrationListSerializer
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        event = self.request.query_params.get("event")

        if event:
            if not event.isdigit():
                raise ValidationError({"event": "Must be a valid event id."})
            queryset = queryset.filter(event_id=int(event))

        return queryset


@extend_schema(tags=["Registrations"])
class RegistrationDeleteView(generics.DestroyAPIView):
    queryset = Registration.objects.all()
    permission_classes = [IsAdminUser]
