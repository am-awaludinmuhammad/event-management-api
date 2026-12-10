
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


@pytest.mark.django_db
def test_public_event_detail_includes_tracks_and_sessions(
    api_client,
    published_event,
    speaker,
):
    from datetime import timedelta

    from apps.events.models.session import Session
    from apps.events.models.track import Track

    track = Track.objects.create(event=published_event, name="Main Stage")
    later = Session.objects.create(
        track=track,
        title="Later Session",
        start_time=published_event.start_date + timedelta(hours=3),
        end_time=published_event.start_date + timedelta(hours=4),
    )
    earlier = Session.objects.create(
        track=track,
        title="Earlier Session",
        start_time=published_event.start_date + timedelta(hours=1),
        end_time=published_event.start_date + timedelta(hours=2),
    )
    earlier.speakers.add(speaker)

    response = api_client.get(
        reverse("event_detail", kwargs={"slug": published_event.slug})
    )

    assert response.status_code == 200
    assert [t["name"] for t in response.data["tracks"]] == ["Main Stage"]

    sessions = response.data["tracks"][0]["sessions"]
    assert [s["id"] for s in sessions] == [earlier.id, later.id]
    assert sessions[0]["speakers"][0]["name"] == speaker.name
    assert sessions[1]["speakers"] == []


@pytest.mark.django_db
def test_public_event_detail_hides_draft_event_agenda(api_client, draft_event):
    response = api_client.get(
        reverse("event_detail", kwargs={"slug": draft_event.slug})
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_public_event_list_excludes_events_that_already_started(
    api_client,
    admin_user,
    event_data,
):
    from datetime import timedelta

    from django.utils import timezone

    upcoming_event = Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.PUBLISHED,
    )

    past_data = {
        **event_data,
        "slug": "past-event",
        "start_date": timezone.now() - timedelta(days=2),
        "end_date": timezone.now() - timedelta(days=1),
    }
    Event.objects.create(
        created_by=admin_user,
        **past_data,
        status=Event.Status.PUBLISHED,
    )

    response = api_client.get(reverse("event_list"))

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["slug"] == upcoming_event.slug


@pytest.mark.django_db
def test_public_can_search_events_by_title_or_venue(
    api_client,
    admin_user,
    event_data,
):
    for title, venue_name in [
        ("Python Meetup", "Bali Hall"),
        ("Rust Day", "Python Arena"),
        ("Go Day", "Surabaya Hall"),
    ]:
        Event.objects.create(
            created_by=admin_user,
            **{**event_data, "title": title, "venue_name": venue_name},
            status=Event.Status.PUBLISHED,
        )

    response = api_client.get(reverse("event_list"), {"search": "python"})

    assert response.status_code == 200
    assert {event["title"] for event in response.data["results"]} == {
        "Python Meetup",
        "Rust Day",
    }


@pytest.mark.django_db
def test_public_can_filter_events_by_date_range(
    api_client,
    admin_user,
    event_data,
):
    from datetime import timedelta

    from django.utils import timezone

    for title, days in [("Soon", 5), ("Later", 20), ("Much Later", 40)]:
        Event.objects.create(
            created_by=admin_user,
            **{
                **event_data,
                "title": title,
                "start_date": timezone.now() + timedelta(days=days),
                "end_date": timezone.now() + timedelta(days=days, hours=8),
            },
            status=Event.Status.PUBLISHED,
        )

    date_from = (timezone.now() + timedelta(days=10)).date().isoformat()
    date_to = (timezone.now() + timedelta(days=30)).date().isoformat()

    response = api_client.get(
        reverse("event_list"),
        {"start_date_from": date_from, "start_date_to": date_to},
    )

    assert response.status_code == 200
    assert [event["title"] for event in response.data["results"]] == ["Later"]


@pytest.mark.django_db
def test_public_event_list_rejects_invalid_date(api_client):
    response = api_client.get(
        reverse("event_list"),
        {"start_date_from": "not-a-date"},
    )

    assert response.status_code == 400
    assert "start_date_from" in response.data


@pytest.mark.django_db
def test_public_event_responses_hide_registration_count(
    api_client,
    published_event,
):
    list_response = api_client.get(reverse("event_list"))
    detail_response = api_client.get(
        reverse("event_detail", kwargs={"slug": published_event.slug})
    )

    assert "event_registration_count" not in list_response.data["results"][0]
    assert "event_registration_count" not in detail_response.data
