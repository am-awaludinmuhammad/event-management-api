
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAdminUser

from apps.speakers.models import Speaker
from apps.speakers.serializers import SpeakerSerializer
from common.pagination import StandardPagination



@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(
                "search",
                str,
                description="Case-insensitive match on the speaker name.",
                examples=[OpenApiExample("By name")],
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
@extend_schema(tags=["Speakers"])
class SpeakerListCreateView(generics.ListCreateAPIView):
    queryset = Speaker.objects.all()
    serializer_class = SpeakerSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]

        return [IsAdminUser()]


@extend_schema(tags=["Speakers"])
class SpeakerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Speaker.objects.all()
    serializer_class = SpeakerSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]

        return [IsAdminUser()]