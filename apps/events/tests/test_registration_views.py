
from django.urls import reverse
import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from apps.events.models.registration import Registration

User = get_user_model()

REGISTRATION_URL = reverse('registration_create')

pytestmark = pytest.mark.django_db


@pytest.fixture
def registration(participant_user, published_event):
    return Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="Andi Pratama",
        attendee_email="andi@example.com",
        attendee_phone="08123456789",
    )

@pytest.fixture
def registration_payload(published_event):
    return {
        "event": published_event.pk,
        "attendee_name": "John Doe",
        "attendee_email": "john@example.com",
        "attendee_phone": "08123456789",
    }

@pytest.fixture
def participant_user(django_user_model):
    return django_user_model.objects.create_user(
        username="john",
        email="john@example.com",
        password="testpassword123",
        is_staff=False,
    )

def test_guest_can_create_registration(api_client, registration_payload):
    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    assert Registration.objects.count() == 1

    registration = Registration.objects.get()

    assert registration.attendee_name == "John Doe"
    assert registration.attendee_email == "john@example.com"
    assert registration.attendee_phone == "08123456789"

    assert registration.user.email == "john@example.com"
    assert registration.user.is_staff is False
    assert registration.user.is_superuser is False
    assert not registration.user.has_usable_password()

def test_existing_user_is_reused(
    api_client,
    participant_user,
    registration_payload,
):
    participant_user.email = "john@example.com"
    participant_user.save(update_fields=["email"])

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    registration = Registration.objects.get()

    assert registration.user == participant_user
    assert User.objects.filter(email="john@example.com").count() == 1

def test_authenticated_user_can_create_registration(
    api_client,
    participant_user,
    registration_payload,
):
    api_client.force_authenticate(user=participant_user)

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    registration = Registration.objects.get()

    assert registration.user == participant_user

def test_duplicate_registration_returns_400(api_client, registration_payload):
    first_response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert first_response.status_code == status.HTTP_201_CREATED

    second_response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert second_response.status_code == status.HTTP_400_BAD_REQUEST

    assert Registration.objects.count() == 1

def test_registration_with_invalid_event_returns_400(api_client, registration_payload,):
    registration_payload["event"] = 999999

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Registration.objects.count() == 0

def test_registration_with_missing_required_fields_returns_400(api_client):
    response = api_client.post(
        REGISTRATION_URL,
        {},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Registration.objects.count() == 0

def test_registration_with_invalid_email_returns_400(api_client, registration_payload):
    registration_payload["attendee_email"] = "invalid-email"

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Registration.objects.count() == 0


def test_can_register_when_capacity_is_available(
    api_client,
    published_event,
    registration_payload,
):
    published_event.capacity = 2
    published_event.save(update_fields=["capacity"])

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert Registration.objects.filter(event=published_event).count() == 1


def test_can_register_last_available_slot(
    api_client,
    published_event,
    registration_payload,
    participant_user,
    django_user_model,
):
    published_event.capacity = 2
    published_event.save(update_fields=["capacity"])

    Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="Existing Attendee",
        attendee_email="existing@example.com",
    )

    another_user = django_user_model.objects.create_user(
        username="jane",
        email="jane@example.com",
        password="testpassword123",
    )

    registration_payload["attendee_name"] = "Leo"
    registration_payload["attendee_email"] = "leo@example.com"

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert Registration.objects.filter(event=published_event).count() == 2


def test_cannot_register_when_capacity_is_full(
    api_client,
    published_event,
    registration_payload,
    participant_user,
):
    published_event.capacity = 1
    published_event.save(update_fields=["capacity"])

    Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="Existing Attendee",
        attendee_email="existing@example.com",
    )

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Registration.objects.filter(event=published_event).count() == 1


def test_cannot_register_when_capacity_is_exceeded(
    api_client,
    published_event,
    registration_payload,
    participant_user,
):
    published_event.capacity = 2
    published_event.save(update_fields=["capacity"])

    # Fill the event capacity.
    Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="Attendee One",
        attendee_email="one@example.com",
    )

    another_user = type(participant_user).objects.create_user(
        username="attendee2",
        email="two@example.com",
    )

    Registration.objects.create(
        user=another_user,
        event=published_event,
        attendee_name="Attendee Two",
        attendee_email="two@example.com",
    )

    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Registration.objects.filter(event=published_event).count() == 2


def test_register_full_event_returns_400_with_message(
    api_client,
    published_event,
    participant_user,
):
    published_event.capacity = 1
    published_event.save(update_fields=["capacity"])

    Registration.objects.create(
        user=participant_user,
        event=published_event,
        attendee_name="Existing Attendee",
        attendee_email=participant_user.email,
    )

    response = api_client.post(
        REGISTRATION_URL,
        {
            "event": published_event.pk,
            "attendee_name": "Another Person",
            "attendee_email": "another@example.com",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "full" in response.data["non_field_errors"][0]
    assert Registration.objects.filter(event=published_event).count() == 1


def test_register_draft_event_returns_400_with_message(
    api_client,
    draft_event,
):
    response = api_client.post(
        REGISTRATION_URL,
        {
            "event": draft_event.pk,
            "attendee_name": "John Doe",
            "attendee_email": "john@example.com",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "published" in response.data["non_field_errors"][0]
    assert Registration.objects.count() == 0


# ADMIN LIST

def test_admin_can_list_registrations(admin_client, registration):
    response = admin_client.get(reverse("admin_registration_list"))

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1
    assert response.data["results"][0]["id"] == registration.id
    assert response.data["results"][0]["event"] == registration.event_id
    assert (
        response.data["results"][0]["attendee_name"]
        == registration.attendee_name
    )
    assert (
        response.data["results"][0]["attendee_email"]
        == registration.attendee_email
    )


# ADMIN DELETE

def test_admin_can_delete_registration(admin_client, registration):
    response = admin_client.delete(
        reverse("admin_registration_delete", kwargs={"pk": registration.pk})
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Registration.objects.filter(pk=registration.pk).exists()


def test_deleting_registration_frees_event_capacity(
    admin_client,
    registration,
    published_event,
    registration_payload,
    api_client,
):
    published_event.capacity = 1
    published_event.save()

    admin_client.delete(
        reverse("admin_registration_delete", kwargs={"pk": registration.pk})
    )
    response = api_client.post(
        REGISTRATION_URL,
        registration_payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED


def test_deleting_missing_registration_returns_404(admin_client):
    response = admin_client.delete(
        reverse("admin_registration_delete", kwargs={"pk": 999999})
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_participant_cannot_delete_registration(participant_client, registration):
    response = participant_client.delete(
        reverse("admin_registration_delete", kwargs={"pk": registration.pk})
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Registration.objects.filter(pk=registration.pk).exists()


# ADMIN LIST FILTER

def test_admin_can_filter_registrations_by_event(
    admin_client,
    admin_user,
    registration,
    draft_event,
):
    other = Registration.objects.create(
        user=admin_user,
        event=draft_event,
        attendee_name="Budi",
        attendee_email="budi@example.com",
    )

    response = admin_client.get(
        reverse("admin_registration_list"),
        {"event": draft_event.pk},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 1
    assert response.data["results"][0]["id"] == other.id


def test_registration_filter_with_invalid_event_returns_400(admin_client):
    response = admin_client.get(
        reverse("admin_registration_list"),
        {"event": "abc"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "event" in response.data
