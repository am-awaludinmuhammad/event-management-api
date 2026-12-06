import pytest
from django.urls import reverse
from rest_framework import status

from apps.events.models.track import Track

pytestmark = pytest.mark.django_db


# PUBLIC LIST

def test_public_can_list_tracks(api_client, track):
    response = api_client.get(reverse("track_list"))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == track.id
    assert response.data[0]["name"] == track.name


def test_public_can_list_empty_tracks(api_client):
    response = api_client.get(reverse("track_list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


# PUBLIC DETAIL

def test_public_can_retrieve_track(api_client, track):
    response = api_client.get(
        reverse("track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == track.id
    assert response.data["name"] == track.name


def test_public_cannot_retrieve_nonexistent_track(api_client):
    response = api_client.get(
        reverse("track_detail", kwargs={"pk": 99999})
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


# CREATE

def test_admin_can_create_track(admin_client, track_data):
    response = admin_client.post(
        reverse("track_list"),
        track_data,
    )

    assert response.status_code == status.HTTP_201_CREATED

    track = Track.objects.get(name="Workshop")
    assert track.event_id == track_data["event"]


def test_anonymous_cannot_create_track(api_client, track_data):
    response = api_client.post(reverse("track_list"), track_data)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_create_track(participant_client, track_data):
    response = participant_client.post(
        reverse("track_list"),
        track_data,
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_cannot_create_track_without_event(admin_client):
    response = admin_client.post(
        reverse("track_list"),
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
        reverse("track_list"),
        track_data,
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# UPDATE

def test_admin_can_update_track(admin_client, track):
    response = admin_client.patch(
        reverse("track_detail", kwargs={"pk": track.pk}),
        {"name": "Updated Main Stage"},
    )

    assert response.status_code == status.HTTP_200_OK

    track.refresh_from_db()
    assert track.name == "Updated Main Stage"


def test_anonymous_cannot_update_track(api_client, track):
    response = api_client.patch(
        reverse("track_detail", kwargs={"pk": track.pk}),
        {"name": "Updated Main Stage"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_update_track(participant_client, track):
    response = participant_client.patch(
        reverse("track_detail", kwargs={"pk": track.pk}),
        {"name": "Updated Main Stage"},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


# DELETE

def test_admin_can_delete_track(admin_client, track):
    response = admin_client.delete(
        reverse("track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Track.objects.filter(pk=track.pk).exists()


def test_anonymous_cannot_delete_track(api_client, track):
    response = api_client.delete(
        reverse("track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert Track.objects.filter(pk=track.pk).exists()


def test_participant_cannot_delete_track(participant_client, track):
    response = participant_client.delete(
        reverse("track_detail", kwargs={"pk": track.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Track.objects.filter(pk=track.pk).exists()