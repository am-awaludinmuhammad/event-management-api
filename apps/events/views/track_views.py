from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import IsAdminUser

from apps.events.models.track import Track
from apps.events.serializers.track_serializers import TrackSerializer


@extend_schema(tags=["Tracks"])
class TrackListCreateView(generics.ListCreateAPIView):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    permission_classes = [IsAdminUser]


@extend_schema(tags=["Tracks"])
class TrackDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    permission_classes = [IsAdminUser]