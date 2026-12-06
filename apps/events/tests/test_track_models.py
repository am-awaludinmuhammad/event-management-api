import pytest

pytestmark = pytest.mark.django_db


def test_create_track(track, draft_event):
    assert track.pk is not None
    assert track.event == draft_event
    assert track.name == "Main Stage"


def test_track_belongs_to_event(track, draft_event):
    assert draft_event.tracks.count() == 1
    assert draft_event.tracks.first() == track


def test_track_string_representation(track):
    assert str(track) == "Django Conference 2026 - Main Stage"