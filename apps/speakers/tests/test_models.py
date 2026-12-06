
import pytest
from django.db import IntegrityError, transaction

from apps.speakers.models import Speaker

pytestmark = pytest.mark.django_db


def test_create_speaker(speaker):
    assert speaker.pk is not None
    assert speaker.name == "Andi Pratama"
    assert speaker.email == "andi@example.com"
    assert speaker.slug == "andi-pratama"


def test_speaker_slug_is_generated_from_name(speaker):
    assert speaker.slug == "andi-pratama"


def test_speaker_slug_is_unique(speaker):
    second_speaker = Speaker.objects.create(
        name="Andi Pratama",
        email="andi.second@example.com",
    )

    assert second_speaker.slug == "andi-pratama-2"


def test_speaker_slug_does_not_change_when_name_updated(speaker):
    original_slug = speaker.slug

    speaker.name = "Andi Wijaya"
    speaker.save()

    speaker.refresh_from_db()

    assert speaker.name == "Andi Wijaya"
    assert speaker.slug == original_slug


def test_speaker_email_must_be_unique(speaker):
    with pytest.raises(IntegrityError), transaction.atomic():
        Speaker.objects.create(
            name="Budi Santoso",
            email=speaker.email,
        )


def test_speaker_email_cannot_be_empty():
    with pytest.raises(IntegrityError), transaction.atomic():
        Speaker.objects.create(
            name="Budi Santoso",
            email=None,
        )


def test_speaker_ordering_by_name(speaker):
    Speaker.objects.create(
        name="Citra Maharani",
        email="citra@example.com",
    )

    Speaker.objects.create(
        name="Budi Santoso",
        email="budi@example.com",
    )

    speakers = list(
        Speaker.objects.values_list("name", flat=True)
    )

    assert speakers == [
        "Andi Pratama",
        "Budi Santoso",
        "Citra Maharani",
    ]


def test_speaker_string_representation(speaker):
    assert str(speaker) == "Andi Pratama"
