from drf_spectacular.utils import extend_schema
from django.db.models import Prefetch
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.events.models.event import Event
from apps.events.models.session import Session
from apps.events.serializers.event_serializers import (
    EventSerializer,
    PublicEventDetailSerializer,
)
from common.pagination import StandardPagination


@extend_schema(tags=["Events"])
class EventListView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        return Event.objects.filter(
            status=Event.Status.PUBLISHED,
            start_date__gt=timezone.now(),
        )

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