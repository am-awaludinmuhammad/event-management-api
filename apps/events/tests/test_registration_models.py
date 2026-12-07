
from datetime import timedelta

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.events.models.registration import Registration
from apps.events.models.event import Event

pytestmark = pytest.mark.django_db


@pytest.fixture
def event2_data():
    start_date = timezone.now() + timedelta(days=7)

    return {
        "title": "FastAPI Conference 2026",
        "description": "A FastAPI developer conference.",
        "start_date": start_date,
        "end_date": start_date + timedelta(hours=8),
        "capacity": 100,
        "venue_gmaps_link": "https://share.google/bSR6eg3rZsfoYaiBc",
        "venue_name": "Jakarta Convention Center",
        "venue_address": "Jakarta, Indonesia",
    }


@pytest.fixture
def published_event2(admin_user, event2_data):
    return Event.objects.create(
        created_by=admin_user,
        **event2_data,
        status=Event.Status.PUBLISHED,
    )


@pytest.fixture
def registration(participant_user, published_event):
    return Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="John Doe",
        attendee_email="john_doe@example.com",
        attendee_phone="08123456789",
    )


def test_create_registration(registration, participant_user, published_event):
    assert registration.pk is not None
    assert registration.user == participant_user
    assert registration.event == published_event
    assert registration.attendee_name == "John Doe"
    assert registration.attendee_email == "john_doe@example.com"
    assert registration.attendee_phone == "08123456789"

def test_registration_str(registration):
    assert str(registration) == f"John Doe - {registration.event}"

def test_user_can_have_multiple_registrations(registration, participant_user, published_event2):
    second_registration = Registration.objects.create(
        user=participant_user,
        event=published_event2,
        attendee_name="Jonathan Doe",
        attendee_email="jonathan_doe@example.com",
    )

    assert participant_user.registrations.count() == 2
    assert second_registration.user == participant_user

def test_registration_unique_per_user_and_event(registration, participant_user, published_event):
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Registration.objects.create(
                user=participant_user,
                event=published_event,
                attendee_name="Jonathan Doe",
                attendee_email="jonathan_doe@example.com",
            )

def test_registration_cascade_when_user_deleted(registration, participant_user):
    registration_id = registration.pk

    participant_user.delete()

    assert not Registration.objects.filter(
        pk=registration_id
    ).exists()

def test_registration_cascade_when_event_deleted(registration, published_event):
        registration_id = registration.pk

        published_event.delete()

        assert not Registration.objects.filter(
            pk=registration_id
        ).exists()
