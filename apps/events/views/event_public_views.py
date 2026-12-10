from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    extend_schema_view,
)
from django.db.models import Prefetch, Q
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.events.models.event import Event
from apps.events.models.session import Session
from apps.events.serializers.event_serializers import (
    EventSerializer,
    PublicEventDetailSerializer,
    PublicEventFilterSerializer
)
from common.pagination import StandardPagination



@extend_schema_view(
    get=extend_schema(
        parameters=[
            PublicEventFilterSerializer,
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
class EventListView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        queryset = Event.objects.filter(
            status=Event.Status.PUBLISHED,
            start_date__gt=timezone.now(),
        )

        filters = PublicEventFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        params = filters.validated_data

        search = params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(venue_name__icontains=search)
            )
        if "start_date_from" in params:
            queryset = queryset.filter(start_date__date__gte=params["start_date_from"])
        if "start_date_to" in params:
            queryset = queryset.filter(start_date__date__lte=params["start_date_to"])

        return queryset


@extend_schema(tags=["Events"])
class EventDetailView(generics.RetrieveAPIView):
    serializer_class = PublicEventDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        sessions = Session.objects.order_by("start_time").prefetch_related(
            "speakers"
        )

        return (
            Event.objects.filter(status=Event.Status.PUBLISHED)
            .prefetch_related(
                Prefetch("tracks__sessions", queryset=sessions),
            )
        )