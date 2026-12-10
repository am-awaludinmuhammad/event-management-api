from django.db.models import Count, Q
from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics, serializers
from rest_framework.permissions import IsAdminUser

from apps.events.models.event import Event
from apps.events.serializers.event_serializers import EventFilterSerializer, EventSerializer
from common.pagination import StandardPagination



@extend_schema_view(
    get=extend_schema(
        parameters=[
            EventFilterSerializer,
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
@extend_schema(tags=["Events"])
class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        queryset = Event.objects.annotate(
            event_registration_count=Count("registrations"),
        ).order_by("-created_at")

        filters = EventFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        params = filters.validated_data

        if "search" in params and params["search"]:
            term = params["search"]
            queryset = queryset.filter(
                Q(title__icontains=term) | Q(venue_name__icontains=term)
            )
        if "status" in params:
            queryset = queryset.filter(status=params["status"])
        if "start_date_from" in params:
            queryset = queryset.filter(start_date__date__gte=params["start_date_from"])
        if "start_date_to" in params:
            queryset = queryset.filter(start_date__date__lte=params["start_date_to"])
        if "end_date_from" in params:
            queryset = queryset.filter(end_date__date__gte=params["end_date_from"])
        if "end_date_to" in params:
            queryset = queryset.filter(end_date__date__lte=params["end_date_to"])
        if "capacity_min" in params:
            queryset = queryset.filter(capacity__gte=params["capacity_min"])
        if "capacity_max" in params:
            queryset = queryset.filter(capacity__lte=params["capacity_max"])

        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@extend_schema(tags=["Events"])
class EventManageView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.annotate(
        event_registration_count=Count("registrations"),
    )
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]
