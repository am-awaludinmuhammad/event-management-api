import pytest
from django.core.exceptions import ValidationError

from apps.events.models.session import Session

pytestmark = pytest.mark.django_db


def test_create_session(session, track):
    assert session.pk is not None
    assert session.track == track
    assert session.title == "Introduction to Django"
    assert session.start_time < session.end_time


def test_session_belongs_to_track(session, track):
    assert track.sessions.count() == 1
    assert track.sessions.first() == session


def test_session_can_have_multiple_speakers(session, speaker, another_speaker):
    session.speakers.add(speaker, another_speaker)

    assert session.speakers.count() == 2
    assert speaker.sessions.filter(pk=session.pk).exists()
    assert another_speaker.sessions.filter(pk=session.pk).exists()


def test_session_end_time_must_be_after_start_time(session):
    session.end_time = session.start_time

    with pytest.raises(ValidationError):
        session.full_clean()


def test_session_cannot_end_before_start(session):
    session.end_time = session.start_time.replace(
        hour=session.start_time.hour - 1
    )

    with pytest.raises(ValidationError):
        session.full_clean()


def test_session_can_be_deleted_with_track(session, track):
    track_id = track.pk

    track.delete()

    assert not Session.objects.filter(pk=session.pk).exists()