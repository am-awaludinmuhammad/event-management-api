from django.contrib.auth import get_user_model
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
        return create_registration(validated_data)