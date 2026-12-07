from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.events.models.event import Event
from apps.events.serializers.event_serializers import EventSerializer
from common.pagination import StandardPagination


@extend_schema(tags=["Events"])
class EventListView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        return Event.objects.filter(
            status=Event.Status.PUBLISHED
        )

@extend_schema(tags=["Events"])
class EventDetailView(generics.RetrieveAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return Event.objects.filter(
            status=Event.Status.PUBLISHED
        )