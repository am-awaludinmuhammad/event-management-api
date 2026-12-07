import pytest
from rest_framework import status

from apps.events.models.event import Event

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