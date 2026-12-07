
from django.contrib.auth import get_user_model
from django.db import transaction
from django.core.exceptions import ValidationError

from apps.events.models.event import Event
from apps.events.models.registration import Registration

User = get_user_model()


@transaction.atomic
def create_registration(validated_data):
    email = validated_data["attendee_email"].strip().lower()

    # Lock event row to prevent concurrent capacity overflow.
    event = Event.objects.select_for_update().get(
        pk=validated_data["event"].pk
    )

    # Only published events can accept registrations.
    if event.status != Event.Status.PUBLISHED:
        raise ValidationError(
            "Registration is only available for published events."
        )

    # Check existing registration.
    user = User.objects.filter(email__iexact=email).first()

    if user and Registration.objects.filter(
        user=user,
        event=event,
    ).exists():
        raise ValidationError(
            "You are already registered for this event."
        )

    # Check event capacity.
    registration_count = Registration.objects.filter(
        event=event,
    ).count()

    if registration_count >= event.capacity:
        raise ValidationError(
            "Sorry, this event is already full."
        )

    # Create attendee account if not exists.
    if not user:
        username = email.split("@")[0]
        base_username = username
        counter = 1

        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        user = User.objects.create_user(
            username=username,
            email=email,
        )

        user.set_unusable_password()
        user.save(update_fields=["password"])

    return Registration.objects.create(
        user=user,
        event=event,
        attendee_name=validated_data["attendee_name"],
        attendee_email=email,
        attendee_phone=validated_data.get("attendee_phone", ""),
    )