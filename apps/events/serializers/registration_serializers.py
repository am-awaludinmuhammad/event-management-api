from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from apps.events.models.registration import Registration
from apps.events.services.registration_services import create_registration

User = get_user_model()


class RegistrationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Registration
        fields = [
            "id",
            "event",
            "attendee_name",
            "attendee_email",
            "attendee_phone",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        email = attrs["attendee_email"].strip().lower()

        user = User.objects.filter(email__iexact=email).first()

        if user and Registration.objects.filter(
            user=user,
            event=attrs["event"],
        ).exists():
            raise serializers.ValidationError({
                "event": "You are already registered for this event."
            })

        return attrs

    def create(self, validated_data):
        try:
            return create_registration(validated_data)
        except DjangoValidationError as exc:
            # Business-rule errors (event full, not published, duplicate)
            # must be a 400 instead of an unhandled server error.
            raise serializers.ValidationError({
                "non_field_errors": exc.messages
            })


class RegistrationListSerializer(serializers.ModelSerializer):
    event_title = serializers.CharField(
        source="event.title",
        read_only=True,
    )
    event_start_date = serializers.DateTimeField(
        source="event.start_date",
        read_only=True,
    )

    class Meta:
        model = Registration
        fields = [
            "id",
            "event",
            "event_title",
            "event_start_date",
            "attendee_name",
            "attendee_email",
            "attendee_phone",
            "created_at",
        ]
        read_only_fields = fields

