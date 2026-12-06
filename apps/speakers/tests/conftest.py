import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.speakers.models import Speaker


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_user(
        username="speaker_admin",
        password="testpassword123",
        is_staff=True,
    )


@pytest.fixture
def participant(django_user_model):
    return django_user_model.objects.create_user(
        username="speaker_participant",
        password="testpassword123",
        is_staff=False,
    )


@pytest.fixture
def admin_client(api_client, admin_user):
    response = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": admin_user.username,
            "password": "testpassword123",
        },
    )

    assert response.status_code == status.HTTP_200_OK

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
    )

    return api_client


@pytest.fixture
def participant_client(api_client, participant):
    response = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": participant.username,
            "password": "testpassword123",
        },
    )

    assert response.status_code == status.HTTP_200_OK

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
    )

    return api_client


@pytest.fixture
def speaker_data():
    return {
        "name": "Andi Pratama",
        "email": "andi@example.com",
        "bio": "Software engineer dan technology enthusiast.",
        "photo": "https://example.com/andi.jpg",
        "company": "Nusantara Digital",
        "job_title": "Software Engineer",
    }


@pytest.fixture
def speaker(db, speaker_data):
    return Speaker.objects.create(**speaker_data)