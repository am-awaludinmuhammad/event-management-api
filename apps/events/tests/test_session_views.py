import pytest

from django.urls import reverse
from rest_framework import status

from apps.events.models.session import Session

pytestmark = pytest.mark.django_db


# PUBLIC LIST

def test_public_can_list_sessions(api_client, session):
    response = api_client.get(reverse("session_list"))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == session.id
    assert response.data[0]["title"] == session.title
    assert "track" in response.data[0]


def test_public_can_list_empty_sessions(api_client):
    response = api_client.get(reverse("session_list"))

    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


# PUBLIC DETAIL

def test_public_can_retrieve_session(api_client, session):
    response = api_client.get(
        reverse("session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == session.id
    assert response.data["title"] == session.title


def test_public_cannot_retrieve_nonexistent_session(api_client):
    response = api_client.get(
        reverse("session_detail", kwargs={"pk": 99999})
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


# CREATE

def test_admin_can_create_session(admin_client, track, speaker):
    data = {
        "track": track.id,
        "speakers": [speaker.id],
        "title": "Advanced Django",
        "description": "Advanced Django concepts",
        "start_time": "2026-12-20T10:00:00+07:00",
        "end_time": "2026-12-20T11:00:00+07:00",
    }

    response = admin_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_201_CREATED

    session = Session.objects.get(title="Advanced Django")
    assert session.track == track
    assert session.speakers.filter(pk=speaker.pk).exists()


def test_anonymous_cannot_create_session(api_client, track):
    data = {
        "track": track.id,
        "title": "Advanced Django",
        "start_time": "2026-12-20T10:00:00+07:00",
        "end_time": "2026-12-20T11:00:00+07:00",
    }

    response = api_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_create_session(participant_client, track):
    data = {
        "track": track.id,
        "title": "Advanced Django",
        "start_time": "2026-12-20T10:00:00+07:00",
        "end_time": "2026-12-20T11:00:00+07:00",
    }

    response = participant_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_cannot_create_session_with_invalid_time(
    admin_client,
    track,
):
    data = {
        "track": track.id,
        "title": "Invalid Session",
        "start_time": "2026-12-20T11:00:00+07:00",
        "end_time": "2026-12-20T10:00:00+07:00",
    }

    response = admin_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_admin_cannot_create_session_with_invalid_track(admin_client):
    data = {
        "track": 99999,
        "title": "Invalid Track Session",
        "start_time": "2026-12-20T10:00:00+07:00",
        "end_time": "2026-12-20T11:00:00+07:00",
    }

    response = admin_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# SCHEDULING CONFLICT

def test_admin_cannot_create_overlapping_session(
    admin_client,
    session,
    track,
):
    data = {
        "track": track.id,
        "title": "Conflicting Session",
        "start_time": session.start_time.isoformat(),
        "end_time": session.end_time.isoformat(),
    }

    response = admin_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Session.objects.count() == 1


def test_admin_can_create_session_in_different_track(
    admin_client,
    session,
    draft_event,
):
    from apps.events.models.track import Track

    another_track = Track.objects.create(
        event=draft_event,
        name="Workshop",
    )

    data = {
        "track": another_track.id,
        "title": "Parallel Session",
        "start_time": session.start_time.isoformat(),
        "end_time": session.end_time.isoformat(),
    }

    response = admin_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_201_CREATED


def test_admin_can_create_adjacent_sessions(
    admin_client,
    session,
    track,
):
    data = {
        "track": track.id,
        "title": "Next Session",
        "start_time": session.end_time.isoformat(),
        "end_time": (
            session.end_time.replace(
                hour=session.end_time.hour + 1
            )
        ).isoformat(),
    }

    response = admin_client.post(reverse("session_list"), data)

    assert response.status_code == status.HTTP_201_CREATED


# UPDATE

def test_admin_can_update_session(admin_client, session):
    response = admin_client.patch(
        reverse("session_detail", kwargs={"pk": session.pk}),
        {"title": "Updated Session"},
    )

    assert response.status_code == status.HTTP_200_OK

    session.refresh_from_db()
    assert session.title == "Updated Session"


def test_admin_cannot_update_session_with_scheduling_conflict(
    admin_client,
    session,
    track,
):
    from datetime import timedelta

    another_session = Session.objects.create(
        track=track,
        title="Another Session",
        start_time=session.end_time,
        end_time=session.end_time + timedelta(hours=1),
    )

    response = admin_client.patch(
        reverse("session_detail", kwargs={"pk": another_session.pk}),
        {
            "start_time": session.start_time.isoformat(),
            "end_time": session.end_time.isoformat(),
        },
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_anonymous_cannot_update_session(api_client, session):
    response = api_client.patch(
        reverse("session_detail", kwargs={"pk": session.pk}),
        {"title": "Updated Session"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_update_session(participant_client, session):
    response = participant_client.patch(
        reverse("session_detail", kwargs={"pk": session.pk}),
        {"title": "Updated Session"},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


# DELETE

def test_admin_can_delete_session(admin_client, session):
    response = admin_client.delete(
        reverse("session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Session.objects.filter(pk=session.pk).exists()


def test_anonymous_cannot_delete_session(api_client, session):
    response = api_client.delete(
        reverse("session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert Session.objects.filter(pk=session.pk).exists()


def test_participant_cannot_delete_session(participant_client, session):
    response = participant_client.delete(
        reverse("session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Session.objects.filter(pk=session.pk).exists()