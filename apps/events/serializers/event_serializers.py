
from rest_framework import serializers

from apps.events.models.event import Event
from apps.events.models.session import Session
from apps.events.models.track import Track
from apps.events.serializers.session_serializers import SessionSpeakerSerializer


class EventSerializer(serializers.ModelSerializer):
    event_registration_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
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
            "event_registration_count",
        ]
        read_only_fields = [
            "id",
            "slug",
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


class EventFilterSerializer(serializers.Serializer):
    """Query parameters of the admin event list (validation + docs)."""

    search = serializers.CharField(
        required=False,
        allow_blank=True,
        trim_whitespace=True,
        help_text="Case-insensitive match on event title or venue name.",
    )
    status = serializers.ChoiceField(
        choices=Event.Status.choices,
        required=False,
        help_text="Exact event status.",
    )
    start_date_from = serializers.DateField(
        required=False,
        help_text="Events starting on or after this date (YYYY-MM-DD).",
    )
    start_date_to = serializers.DateField(
        required=False,
        help_text="Events starting on or before this date (YYYY-MM-DD).",
    )
    end_date_from = serializers.DateField(
        required=False,
        help_text="Events ending on or after this date (YYYY-MM-DD).",
    )
    end_date_to = serializers.DateField(
        required=False,
        help_text="Events ending on or before this date (YYYY-MM-DD).",
    )
    capacity_min = serializers.IntegerField(
        required=False,
        min_value=0,
        help_text="Minimum capacity (inclusive).",
    )
    capacity_max = serializers.IntegerField(
        required=False,
        min_value=0,
        help_text="Maximum capacity (inclusive).",
    )

    def validate(self, attrs):
        date_ranges = [
            ("start_date_from", "start_date_to"),
            ("end_date_from", "end_date_to"),
        ]

        for start_field, end_field in date_ranges:
            start = attrs.get(start_field)
            end = attrs.get(end_field)

            if start and end and start > end:
                raise serializers.ValidationError({
                    end_field: "Must be greater than or equal to the start date."
                })

        capacity_min = attrs.get("capacity_min")
        capacity_max = attrs.get("capacity_max")

        if (
            capacity_min is not None
            and capacity_max is not None
            and capacity_min > capacity_max
        ):
            raise serializers.ValidationError({
                "capacity_max": "Must be greater than or equal to capacity_min."
            })

        return attrs


class PublicEventFilterSerializer(serializers.Serializer):
    """Query parameters of the public event list (validation + docs)."""

    search = serializers.CharField(
        required=False,
        help_text="Case-insensitive match on the event title or venue name.",
    )
    start_date_from = serializers.DateField(
        required=False,
        help_text="Events starting on or after this date (YYYY-MM-DD).",
    )
    start_date_to = serializers.DateField(
        required=False,
        help_text="Events starting on or before this date (YYYY-MM-DD).",
    )
    end_date_from = serializers.DateField(
        required=False,
        help_text="Events ending on or after this date (YYYY-MM-DD).",
    )
    end_date_to = serializers.DateField(
        required=False,
        help_text="Events ending on or before this date (YYYY-MM-DD).",
    )

    
    def validate(self, attrs):
        date_ranges = [
            ("start_date_from", "start_date_to"),
            ("end_date_from", "end_date_to"),
        ]

        for start_field, end_field in date_ranges:
            start = attrs.get(start_field)
            end = attrs.get(end_field)

            if start and end and start > end:
                raise serializers.ValidationError({
                    end_field: "Must be greater than or equal to the start date."
                })

        return attrs
