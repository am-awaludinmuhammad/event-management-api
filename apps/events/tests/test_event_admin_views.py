from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework import status

from apps.events.models.event import Event
from apps.events.models.registration import Registration

BASE_URL = "/api/v1/admin/events/"


@pytest.fixture
def events_with_different_statuses(admin_user, event_data):
    events = []

    for event_status in Event.Status.values:
        events.append(
            Event.objects.create(
                created_by=admin_user,
                **event_data,
                status=event_status,
            )
        )

    return events


@pytest.mark.django_db
def test_admin_can_list_all_events(admin_client, events_with_different_statuses):
    response = admin_client.get(BASE_URL)

    assert response.status_code == status.HTTP_200_OK

    returned_statuses = {
        event["status"] for event in response.data["results"]
    }

    assert returned_statuses == set(Event.Status.values)
    assert response.data["count"] == len(Event.Status.values)


@pytest.mark.django_db
def test_admin_event_list_is_paginated(admin_client, events_with_different_statuses):
    response = admin_client.get(BASE_URL, {"page_size": 1})

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1
    assert response.data["count"] == len(Event.Status.values)
    assert response.data["next"] is not None


@pytest.mark.django_db
def test_admin_can_create_event(admin_client, admin_user, event_data):
    payload = {
        **event_data,
        "status": Event.Status.PUBLISHED,
    }

    response = admin_client.post(BASE_URL, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED

    event = Event.objects.get(pk=response.data["id"])

    assert event.title == payload["title"]
    assert event.status == Event.Status.PUBLISHED
    assert event.created_by == admin_user


@pytest.mark.django_db
def test_admin_can_retrieve_event(admin_client, events_with_different_statuses):
    event = events_with_different_statuses[0]

    response = admin_client.get(f"{BASE_URL}{event.pk}/")

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == event.pk
    assert response.data["slug"] == event.slug


@pytest.mark.django_db
def test_admin_can_update_event(admin_client, admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    payload = {
        **event_data,
        "title": "Updated Django Conference",
        "status": Event.Status.PUBLISHED,
    }

    response = admin_client.put(
        f"{BASE_URL}{event.pk}/",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    event.refresh_from_db()

    assert event.title == "Updated Django Conference"
    assert event.slug == "updated-django-conference"
    assert event.status == Event.Status.PUBLISHED


@pytest.mark.django_db
def test_admin_can_partially_update_event(admin_client, admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    response = admin_client.patch(
        f"{BASE_URL}{event.pk}/",
        {"status": Event.Status.PUBLISHED},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    event.refresh_from_db()

    assert event.status == Event.Status.PUBLISHED
    assert event.title == event_data["title"]


@pytest.mark.django_db
def test_admin_can_delete_event(admin_client, admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    response = admin_client.delete(f"{BASE_URL}{event.pk}/")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Event.objects.filter(pk=event.pk).exists()


@pytest.mark.django_db
def test_participant_cannot_list_events(participant_client):
    response = participant_client.get(BASE_URL)

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_participant_cannot_create_event(
    participant_client,
    event_data,
):
    payload = {
        **event_data,
        "status": Event.Status.PUBLISHED,
    }

    response = participant_client.post(
        BASE_URL,
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_anonymous_user_cannot_list_events(api_client):
    response = api_client.get(BASE_URL)

    assert response.status_code in [
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    ]


@pytest.mark.django_db
def test_admin_event_list_includes_registration_count(
    admin_client,
    admin_user,
    participant_user,
    published_event,
):
    Registration.objects.create(
        user=admin_user,
        event=published_event,
        attendee_name="Admin",
        attendee_email="admin@example.com",
    )
    Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="Participant",
        attendee_email="participant@example.com",
    )

    response = admin_client.get(BASE_URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["results"][0]["event_registration_count"] == 2

    detail = admin_client.get(f"{BASE_URL}{published_event.pk}/")

    assert detail.data["event_registration_count"] == 2


@pytest.mark.django_db
def test_admin_can_search_events_by_title_or_venue(
    admin_client,
    admin_user,
    event_data,
):
    Event.objects.create(
        created_by=admin_user,
        **{**event_data, "title": "Python Meetup", "venue_name": "Bali Hall"},
    )
    Event.objects.create(
        created_by=admin_user,
        **{**event_data, "title": "Rust Day", "venue_name": "Python Arena"},
    )
    Event.objects.create(
        created_by=admin_user,
        **{**event_data, "title": "Go Day", "venue_name": "Surabaya Hall"},
    )

    response = admin_client.get(BASE_URL, {"search": "python"})

    assert response.status_code == status.HTTP_200_OK
    assert {event["title"] for event in response.data["results"]} == {
        "Python Meetup",
        "Rust Day",
    }


@pytest.mark.django_db
def test_admin_can_filter_events_by_status(
    admin_client,
    events_with_different_statuses,
):
    response = admin_client.get(BASE_URL, {"status": Event.Status.DRAFT})

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 1
    assert response.data["results"][0]["status"] == Event.Status.DRAFT


@pytest.mark.django_db
def test_admin_can_filter_events_by_start_and_end_date(
    admin_client,
    admin_user,
    event_data,
):
    first = Event.objects.create(
        created_by=admin_user,
        **{
            **event_data,
            "title": "First",
            "start_date": timezone.now() + timedelta(days=5),
            "end_date": timezone.now() + timedelta(days=6),
        },
    )
    second = Event.objects.create(
        created_by=admin_user,
        **{
            **event_data,
            "title": "Second",
            "start_date": timezone.now() + timedelta(days=20),
            "end_date": timezone.now() + timedelta(days=21),
        },
    )

    start_from = (timezone.now() + timedelta(days=10)).date().isoformat()
    end_to = (timezone.now() + timedelta(days=7)).date().isoformat()

    after = admin_client.get(BASE_URL, {"start_date_from": start_from})
    before = admin_client.get(BASE_URL, {"end_date_to": end_to})

    assert [e["id"] for e in after.data["results"]] == [second.pk]
    assert [e["id"] for e in before.data["results"]] == [first.pk]


@pytest.mark.django_db
def test_admin_can_filter_events_by_capacity(
    admin_client,
    admin_user,
    event_data,
):
    for title, capacity in [("Small", 10), ("Medium", 100), ("Large", 500)]:
        Event.objects.create(
            created_by=admin_user,
            **{**event_data, "title": title, "capacity": capacity},
        )

    response = admin_client.get(
        BASE_URL,
        {"capacity_min": 50, "capacity_max": 200},
    )

    assert response.status_code == status.HTTP_200_OK
    assert [e["title"] for e in response.data["results"]] == ["Medium"]


@pytest.mark.django_db
def test_admin_event_list_rejects_invalid_filters(admin_client):
    response = admin_client.get(
        BASE_URL,
        {"status": "unknown", "start_date_from": "not-a-date"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "status" in response.data
    assert "start_date_from" in response.data
