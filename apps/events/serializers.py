
from rest_framework import serializers

from apps.events.models.event import Event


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
