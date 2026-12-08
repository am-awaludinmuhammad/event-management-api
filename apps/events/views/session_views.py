from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics
from rest_framework.permissions import IsAdminUser

from apps.events.models.session import Session
from apps.events.serializers.session_serializers import SessionSerializer


@extend_schema(
    tags=["Sessions"],
    parameters=[
        OpenApiParameter("event", int, description="Filter by event id"),
        OpenApiParameter("track", int, description="Filter by track id"),
    ],
)
class SessionListCreateView(generics.ListCreateAPIView):
    queryset = Session.objects.prefetch_related("speakers")
    serializer_class = SessionSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        if params.get("event", "").isdigit():
            queryset = queryset.filter(track__event_id=params["event"])
        if params.get("track", "").isdigit():
            queryset = queryset.filter(track_id=params["track"])
        return queryset.order_by("start_time")


@extend_schema(tags=["Sessions"])
class SessionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Session.objects.all()
    serializer_class = SessionSerializer
    permission_classes = [IsAdminUser]