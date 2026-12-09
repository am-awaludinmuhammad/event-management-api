
import pytest
from django.urls import reverse
from rest_framework import status

from apps.speakers.models import Speaker

pytestmark = pytest.mark.django_db


# PUBLIC LIST
def test_public_can_list_speakers(api_client, speaker):
    response = api_client.get(reverse("speaker_list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 1
    assert response.data["next"] is None
    assert response.data["previous"] is None

    results = response.data["results"]

    assert len(results) == 1
    assert results[0]["id"] == speaker.id
    assert results[0]["name"] == speaker.name


def test_public_can_list_empty_speakers(api_client):
    response = api_client.get(reverse("speaker_list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 0
    assert response.data["next"] is None
    assert response.data["previous"] is None
    assert response.data["results"] == []

# PUBLIC DETAIL

def test_public_can_retrieve_speaker_by_id(api_client, speaker):
    response = api_client.get(
        reverse("speaker_detail", kwargs={"pk": speaker.pk})
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == speaker.id
    assert response.data["name"] == speaker.name


def test_public_cannot_retrieve_nonexistent_speaker(api_client):
    response = api_client.get(
        reverse("speaker_detail", kwargs={"pk": 99999})
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


# CREATE SPEAKER

def test_admin_can_create_speaker(admin_client, speaker_data):
    response = admin_client.post(
        reverse("speaker_list"),
        speaker_data,
    )

    assert response.status_code == status.HTTP_201_CREATED

    speaker = Speaker.objects.get(email=speaker_data["email"])

    assert speaker.name == speaker_data["name"]
    assert speaker.slug == "andi-pratama"


def test_anonymous_cannot_create_speaker(api_client, speaker_data):
    response = api_client.post(
        reverse("speaker_list"),
        speaker_data,
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_create_speaker(participant_client, speaker_data):
    response = participant_client.post(
        reverse("speaker_list"),
        speaker_data,
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_cannot_create_speaker_with_duplicate_email(
    admin_client,
    speaker,
    speaker_data,
):
    speaker_data["email"] = speaker.email

    response = admin_client.post(
        reverse("speaker_list"),
        speaker_data,
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_admin_cannot_create_speaker_without_email(
    admin_client,
    speaker_data,
):
    speaker_data["email"] = ""

    response = admin_client.post(
        reverse("speaker_list"),
        speaker_data,
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# UPDATE SPEAKER

def test_admin_can_update_speaker(admin_client, speaker):
    response = admin_client.patch(
        reverse("speaker_detail", kwargs={"pk": speaker.pk}),
        {"name": "Andi Wijaya"},
    )

    assert response.status_code == status.HTTP_200_OK

    speaker.refresh_from_db()

    assert speaker.name == "Andi Wijaya"
    assert speaker.slug == "andi-pratama"


def test_anonymous_cannot_update_speaker(api_client, speaker):
    response = api_client.patch(
        reverse("speaker_detail", kwargs={"pk": speaker.pk}),
        {"name": "Andi Wijaya"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_update_speaker(participant_client, speaker):
    response = participant_client.patch(
        reverse("speaker_detail", kwargs={"pk": speaker.pk}),
        {"name": "Andi Wijaya"},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_cannot_update_speaker_with_duplicate_email(
    admin_client,
    speaker,
):
    another_speaker = Speaker.objects.create(
        name="Budi Santoso",
        email="budi@example.com",
    )

    response = admin_client.patch(
        reverse("speaker_detail", kwargs={"pk": speaker.pk}),
        {"email": another_speaker.email},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# DELETE SPEAKER

def test_admin_can_delete_speaker(admin_client, speaker):
    response = admin_client.delete(
        reverse("speaker_detail", kwargs={"pk": speaker.pk})
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Speaker.objects.filter(pk=speaker.pk).exists()


def test_anonymous_cannot_delete_speaker(api_client, speaker):
    response = api_client.delete(
        reverse("speaker_detail", kwargs={"pk": speaker.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert Speaker.objects.filter(pk=speaker.pk).exists()


def test_participant_cannot_delete_speaker(participant_client, speaker):
    response = participant_client.delete(
        reverse("speaker_detail", kwargs={"pk": speaker.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Speaker.objects.filter(pk=speaker.pk).exists()


def test_public_can_search_speakers_by_name(api_client, speaker):
    Speaker.objects.create(name="Budi Santoso", email="budi@example.com")

    response = api_client.get(reverse("speaker_list"), {"search": "ANDI"})

    assert response.status_code == status.HTTP_200_OK
    assert [s["id"] for s in response.data["results"]] == [speaker.id]


def test_speaker_search_without_match_returns_empty(api_client, speaker):
    response = api_client.get(reverse("speaker_list"), {"search": "zzz"})

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 0
    assert response.data["results"] == []


def test_speaker_search_does_not_match_email(api_client, speaker):
    response = api_client.get(
        reverse("speaker_list"),
        {"search": speaker.email},
    )

    assert response.data["count"] == 0
