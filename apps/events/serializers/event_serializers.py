
from rest_framework import serializers

from apps.events.models.event import Event
from apps.events.models.session import Session
from apps.events.models.track import Track
from apps.events.serializers.session_serializers import SessionSpeakerSerializer


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "id",
            "created_by",
            "title",
            "slug",
            "description",
            "start_date",
            "end_date",
            "capacity",
            "venue_name",
            "venue_address",
            "venue_gmaps_link",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "slug",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        start_date = attrs.get(
            "start_date",
            getattr(self.instance, "start_date", None),
        )
        end_date = attrs.get(
            "end_date",
            getattr(self.instance, "end_date", None),
        )

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be after start date."
            })

        if self.instance is None and attrs.get("capacity", 0) <= 0:
            raise serializers.ValidationError({
                "capacity": "Capacity must be greater than zero."
            })

        return attrs


class PublicSessionSerializer(serializers.ModelSerializer):
    speakers = SessionSpeakerSerializer(many=True, read_only=True)

    class Meta:
        model = Session
        fields = [
            "id",
            "title",
            "description",
            "start_time",
            "end_time",
            "speakers",
        ]


class PublicTrackSerializer(serializers.ModelSerializer):
    sessions = serializers.SerializerMethodField()

    class Meta:
        model = Track
        fields = ["id", "name", "description", "sessions"]

    def get_sessions(self, track):
        # Uses the prefetched, start_time-ordered sessions of the view.
        return PublicSessionSerializer(track.sessions.all(), many=True).data


class PublicEventDetailSerializer(EventSerializer):
    """Event detail for public pages, including its agenda."""

    tracks = PublicTrackSerializer(many=True, read_only=True)

    class Meta(EventSerializer.Meta):
        fields = EventSerializer.Meta.fields + ["tracks"]
