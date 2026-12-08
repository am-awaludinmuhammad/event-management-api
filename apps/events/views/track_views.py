from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics
from rest_framework.permissions import IsAdminUser

from apps.events.models.track import Track
from apps.events.serializers.track_serializers import TrackSerializer


@extend_schema(
    tags=["Tracks"],
    parameters=[OpenApiParameter("event", int, description="Filter by event id")],
)
class TrackListCreateView(generics.ListCreateAPIView):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        event_id = self.request.query_params.get("event")
        if event_id and event_id.isdigit():
            queryset = queryset.filter(event_id=event_id)
        return queryset


@extend_schema(tags=["Tracks"])
class TrackDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    permission_classes = [IsAdminUser]