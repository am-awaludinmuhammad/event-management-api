import pytest
from django.db import IntegrityError, transaction

from apps.events.models.event import Event


@pytest.mark.django_db
def test_create_event(admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
        status=Event.Status.DRAFT,
    )

    assert event.pk is not None
    assert event.title == 'Django Conference 2026'
    assert event.created_by == admin_user


@pytest.mark.django_db
def test_event_generates_slug_from_title(admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    assert event.slug == 'django-conference-2026'


@pytest.mark.django_db
def test_event_generates_unique_slug(admin_user, event_data):
    first_event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    second_event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    assert first_event.slug == 'django-conference-2026'
    assert second_event.slug == 'django-conference-2026-2'


@pytest.mark.django_db
def test_event_slug_changes_when_title_updated(admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    event.title = 'Python Conference 2026'
    event.save()

    assert event.slug == 'python-conference-2026'


@pytest.mark.django_db
def test_event_string_representation(admin_user, event_data):
    event = Event.objects.create(
        created_by=admin_user,
        **event_data,
    )

    assert str(event) == event.title


@pytest.mark.django_db
def test_event_capacity_must_be_positive(admin_user, event_data):
    event_data['capacity'] = 0

    with pytest.raises(IntegrityError), transaction.atomic():
        Event.objects.create(
            created_by=admin_user,
            **event_data,
        )


@pytest.mark.django_db
def test_event_end_date_must_be_after_start_date(admin_user, event_data):
    event_data['end_date'] = event_data['start_date']

    with pytest.raises(IntegrityError), transaction.atomic():
        Event.objects.create(
            created_by=admin_user,
            **event_data,
        )