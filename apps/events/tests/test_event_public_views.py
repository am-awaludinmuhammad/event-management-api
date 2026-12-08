
import pytest
from django.urls import reverse

from apps.events.models.event import Event


@pytest.mark.django_db
def test_public_can_list_published_events(api_client, published_event):
    response = api_client.get(reverse("event_list"))

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["next"] is None
    assert response.data["previous"] is None
    assert len(response.data["results"]) == 1
    assert response.data["results"][0]["slug"] == published_event.slug


@pytest.mark.django_db
def test_public_only_returns_published_events(
    api_client,
    admin_user,
    event_data,
):
    published_event = Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.PUBLISHED,
    )

    Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.DRAFT,
    )

    Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.CANCELLED,
    )

    response = api_client.get(reverse("event_list"))

    assert response.status_code == 200
    assert response.data["count"] == 1

    assert {
        event_data["slug"]
        for event_data in response.data["results"]
    } == {published_event.slug}
