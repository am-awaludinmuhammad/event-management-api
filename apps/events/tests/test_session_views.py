import pytest

from django.urls import reverse
from rest_framework import status

from apps.events.models.session import Session

pytestmark = pytest.mark.django_db

# UNAUTHORIZED LIST

def test_unauthenticated_user_cannot_list_sessions(api_client):
    response = api_client.get(reverse("admin_session_list"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


# UNAUTHORIZED DETAIL

def test_unauthenticated_user_cannot_retrieve_session(api_client, session):
    response = api_client.get(
        reverse("admin_session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_non_admin_user_cannot_list_sessions(participant_client):
    response = participant_client.get(reverse("admin_session_list"))

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_non_admin_user_cannot_retrieve_session(participant_client, session):
    response = participant_client.get(
        reverse("admin_session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN

# CREATE

def test_admin_can_create_session(admin_client, track, speaker):
    from datetime import timedelta

    start_time = track.event.start_date + timedelta(hours=3)
    end_time = start_time + timedelta(hours=1)

    data = {
        "track": track.id,
        "speakers": [speaker.id],
        "title": "Advanced Django",
        "description": "Advanced Django concepts",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
    }

    response = admin_client.post(reverse("admin_session_list"), data)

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

    response = api_client.post(reverse("admin_session_list"), data)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_create_session(participant_client, track):
    data = {
        "track": track.id,
        "title": "Advanced Django",
        "start_time": "2026-12-20T10:00:00+07:00",
        "end_time": "2026-12-20T11:00:00+07:00",
    }

    response = participant_client.post(reverse("admin_session_list"), data)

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

    response = admin_client.post(reverse("admin_session_list"), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_admin_cannot_create_session_with_invalid_track(admin_client):
    data = {
        "track": 99999,
        "title": "Invalid Track Session",
        "start_time": "2026-12-20T10:00:00+07:00",
        "end_time": "2026-12-20T11:00:00+07:00",
    }

    response = admin_client.post(reverse("admin_session_list"), data)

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

    response = admin_client.post(reverse("admin_session_list"), data)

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

    response = admin_client.post(reverse("admin_session_list"), data)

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

    response = admin_client.post(reverse("admin_session_list"), data)

    assert response.status_code == status.HTTP_201_CREATED


# UPDATE

def test_admin_can_update_session(admin_client, session):
    response = admin_client.patch(
        reverse("admin_session_detail", kwargs={"pk": session.pk}),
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
        reverse("admin_session_detail", kwargs={"pk": another_session.pk}),
        {
            "start_time": session.start_time.isoformat(),
            "end_time": session.end_time.isoformat(),
        },
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_anonymous_cannot_update_session(api_client, session):
    response = api_client.patch(
        reverse("admin_session_detail", kwargs={"pk": session.pk}),
        {"title": "Updated Session"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_participant_cannot_update_session(participant_client, session):
    response = participant_client.patch(
        reverse("admin_session_detail", kwargs={"pk": session.pk}),
        {"title": "Updated Session"},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


# DELETE

def test_admin_can_delete_session(admin_client, session):
    response = admin_client.delete(
        reverse("admin_session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Session.objects.filter(pk=session.pk).exists()


def test_anonymous_cannot_delete_session(api_client, session):
    response = api_client.delete(
        reverse("admin_session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert Session.objects.filter(pk=session.pk).exists()


def test_participant_cannot_delete_session(participant_client, session):
    response = participant_client.delete(
        reverse("admin_session_detail", kwargs={"pk": session.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Session.objects.filter(pk=session.pk).exists()

@pytest.mark.django_db
def test_admin_can_filter_sessions_by_event_and_track(admin_client, session):
    url = reverse("admin_session_list")

    by_event = admin_client.get(url, {"event": session.track.event_id})
    by_track = admin_client.get(url, {"track": session.track_id})
    other = admin_client.get(url, {"event": session.track.event_id + 999})

    assert [s["id"] for s in by_event.data] == [session.id]
    assert [s["id"] for s in by_track.data] == [session.id]
    assert other.data == []


@pytest.mark.django_db
def test_session_response_includes_speaker_details(admin_client, session, speaker):
    session.speakers.add(speaker)

    response = admin_client.get(reverse("admin_session_list"))

    assert response.status_code == status.HTTP_200_OK
    item = response.data[0]
    assert item["speakers"] == [speaker.id]
    assert item["speakers_detail"][0]["name"] == speaker.name


# EVENT DATE RANGE

def test_admin_cannot_create_session_before_event_start(admin_client, track):
    from datetime import timedelta

    event = track.event

    data = {
        "track": track.id,
        "title": "Too Early Session",
        "start_time": (event.start_date - timedelta(hours=1)).isoformat(),
        "end_time": (event.start_date + timedelta(hours=1)).isoformat(),
    }

    response = admin_client.post(reverse("admin_session_list"), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "start_time" in response.data


def test_admin_cannot_create_session_after_event_end(admin_client, track):
    from datetime import timedelta

    event = track.event

    data = {
        "track": track.id,
        "title": "Too Late Session",
        "start_time": (event.end_date - timedelta(hours=1)).isoformat(),
        "end_time": (event.end_date + timedelta(hours=1)).isoformat(),
    }

    response = admin_client.post(reverse("admin_session_list"), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "end_time" in response.data


def test_admin_cannot_update_session_outside_event_range(admin_client, track):
    from datetime import timedelta

    event = track.event

    in_range_session = Session.objects.create(
        track=track,
        title="In Range Session",
        start_time=event.start_date + timedelta(hours=1),
        end_time=event.start_date + timedelta(hours=2),
    )

    response = admin_client.patch(
        reverse("admin_session_detail", kwargs={"pk": in_range_session.pk}),
        {"end_time": (event.end_date + timedelta(hours=1)).isoformat()},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "end_time" in response.data
