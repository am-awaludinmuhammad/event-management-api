import pytest
from django.urls import reverse
from rest_framework import status

from apps.events.models.track import Track

pytestmark = pytest.mark.django_db


# UNAUTHORIZED LIST

def test_unauthenticated_user_cannot_list_tracks(api_client):
    response = api_client.get(reverse("admin_track_list"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


# UNAUTHORIZED DETAIL

def test_unauthenticated_user_cannot_retrieve_track(api_client, track):
    response = api_client.get(
        reverse("admin_track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_non_admin_user_cannot_list_tracks(participant_client):
    response = participant_client.get(reverse("admin_track_list"))

    assert response.status_code == status.HTTP_403_FORBIDDEN

# CREATE

def test_admin_can_create_track(admin_client, track_data):
    response = admin_client.post(
        reverse("admin_track_list"),
        track_data,
    )

    assert response.status_code == status.HTTP_201_CREATED

    track = Track.objects.get(name="Workshop")
    assert track.event_id == track_data["event"]


def test_anonymous_cannot_create_track(api_client, track_data):
    response = api_client.post(reverse("admin_track_list"), track_data)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_create_track(participant_client, track_data):
    response = participant_client.post(
        reverse("admin_track_list"),
        track_data,
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_cannot_create_track_without_event(admin_client):
    response = admin_client.post(
        reverse("admin_track_list"),
        {
            "name": "Workshop",
            "description": "Workshop sessions",
        },
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_admin_cannot_create_track_with_invalid_event(
    admin_client,
    track_data,
):
    track_data["event"] = 99999

    response = admin_client.post(
        reverse("admin_track_list"),
        track_data,
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# UPDATE

def test_admin_can_update_track(admin_client, track):
    response = admin_client.patch(
        reverse("admin_track_detail", kwargs={"pk": track.pk}),
        {"name": "Updated Main Stage"},
    )

    assert response.status_code == status.HTTP_200_OK

    track.refresh_from_db()
    assert track.name == "Updated Main Stage"


def test_anonymous_cannot_update_track(api_client, track):
    response = api_client.patch(
        reverse("admin_track_detail", kwargs={"pk": track.pk}),
        {"name": "Updated Main Stage"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_update_track(participant_client, track):
    response = participant_client.patch(
        reverse("admin_track_detail", kwargs={"pk": track.pk}),
        {"name": "Updated Main Stage"},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


# DELETE

def test_admin_can_delete_track(admin_client, track):
    response = admin_client.delete(
        reverse("admin_track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Track.objects.filter(pk=track.pk).exists()


def test_anonymous_cannot_delete_track(api_client, track):
    response = api_client.delete(
        reverse("admin_track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert Track.objects.filter(pk=track.pk).exists()


def test_participant_cannot_delete_track(participant_client, track):
    response = participant_client.delete(
        reverse("admin_track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Track.objects.filter(pk=track.pk).exists()

@pytest.mark.django_db
def test_admin_can_filter_tracks_by_event(admin_client, track):
    url = reverse("admin_track_list")

    matching = admin_client.get(url, {"event": track.event_id})
    other = admin_client.get(url, {"event": track.event_id + 999})

    assert matching.status_code == status.HTTP_200_OK
    assert [track_data["id"] for track_data in matching.data] == [track.id]
    assert other.data == []
