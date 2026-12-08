from rest_framework import serializers

from apps.events.models.session import Session
from apps.speakers.models import Speaker


class SessionSpeakerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Speaker
        fields = ["id", "name", "company", "job_title", "photo"]


class SessionSerializer(serializers.ModelSerializer):
    speakers_detail = SessionSpeakerSerializer(
        source="speakers", many=True, read_only=True
    )

    class Meta:
        model = Session
        fields = [
            "id",
            "track",
            "speakers",
            "speakers_detail",
            "title",
            "description",
            "start_time",
            "end_time",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        instance = self.instance

        track = attrs.get(
            "track",
            instance.track if instance else None,
        )
        start_time = attrs.get(
            "start_time",
            instance.start_time if instance else None,
        )
        end_time = attrs.get(
            "end_time",
            instance.end_time if instance else None,
        )

        # Validate session duration
        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError({
                "end_time": "End time must be later than start time."
            })

        # Session must fall within the event's date range
        if track:
            event = track.event
            if start_time and start_time < event.start_date:
                raise serializers.ValidationError({
                    "start_time": (
                        "Session must start within the event date range "
                        f"({event.start_date:%Y-%m-%d %H:%M} - "
                        f"{event.end_date:%Y-%m-%d %H:%M} UTC)."
                    )
                })
            if end_time and end_time > event.end_date:
                raise serializers.ValidationError({
                    "end_time": (
                        "Session must end within the event date range "
                        f"({event.start_date:%Y-%m-%d %H:%M} - "
                        f"{event.end_date:%Y-%m-%d %H:%M} UTC)."
                    )
                })

        # Check scheduling conflicts within the same track
        if track and start_time and end_time:
            conflicting_sessions = Session.objects.filter(
                track=track,
                start_time__lt=end_time,
                end_time__gt=start_time,
            )

            # Exclude current session when updating
            if instance:
                conflicting_sessions = conflicting_sessions.exclude(
                    pk=instance.pk
                )

            if conflicting_sessions.exists():
                raise serializers.ValidationError({
                    "start_time": (
                        "This session conflicts with another session "
                        "scheduled in the same track."
                    )
                })

        # Check speaker scheduling conflicts across all tracks
        speakers = attrs.get(
            "speakers",
            instance.speakers.all() if instance else [],
        )

        if speakers and start_time and end_time:
            conflicting_sessions = Session.objects.filter(
                speakers__in=speakers,
                start_time__lt=end_time,
                end_time__gt=start_time,
            ).exclude(
                track__event__status="cancelled"
            ).distinct()

            if instance:
                conflicting_sessions = conflicting_sessions.exclude(
                    pk=instance.pk
                )

            if conflicting_sessions.exists():
                raise serializers.ValidationError({
                    "speakers": (
                        "One or more speakers are already assigned "
                        "to another session during this time."
                    )
                })

        return attrs