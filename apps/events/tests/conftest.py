from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.events.models.event import Event
from apps.events.models.track import Track


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def participant_user(django_user_model):
    return django_user_model.objects.create_user(
        username='participant',
        password='testpassword123',
        is_staff=False,
    )

@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_user(
        username='event_admin',
        password='testpassword123',
        is_staff=True,
    )


@pytest.fixture
def event_data():
    start_date = timezone.now() + timedelta(days=7)

    return {
        'title': 'Django Conference 2026',
        'description': 'A Django developer conference.',
        'start_date': start_date,
        'end_date': start_date + timedelta(hours=8),
        'capacity': 100,
        'venue_gmaps_link': 'https://share.google/bSR6eg3rZsfoYaiBc',
        'venue_name': 'Jakarta Convention Center',
        'venue_address': 'Jakarta, Indonesia',
    }


@pytest.fixture
def published_event(admin_user, event_data):
    return Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.PUBLISHED,
    )


@pytest.fixture
def draft_event(admin_user, event_data):
    return Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.DRAFT,
    )


@pytest.fixture
def cancelled_event(admin_user, event_data):
    return Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.CANCELLED,
    )



@pytest.fixture
def admin_client(api_client, admin_user):
    refresh = RefreshToken.for_user(admin_user)
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
    )
    return api_client


@pytest.fixture
def participant(django_user_model):
    return django_user_model.objects.create_user(
        username="participant",
        password="testpassword123",
        is_staff=False,
    )


@pytest.fixture
def participant_client(api_client, participant):
    refresh = RefreshToken.for_user(participant)
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
    )
    return api_client


# Fixtures for Track model
@pytest.fixture
def track(draft_event):
    return Track.objects.create(
        event=draft_event,
        name="Main Stage",
        description="Main conference sessions",
    )


@pytest.fixture
def track_data(draft_event):
    return {
        "event": draft_event.id,
        "name": "Workshop",
        "description": "Hands-on workshop sessions",
    }