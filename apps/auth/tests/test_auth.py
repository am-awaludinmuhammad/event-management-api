
import pytest

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_user(django_user_model):
    return django_user_model.objects.create_user(
        username="auth_admin",
        password="testpassword123",
        is_staff=True,
    )


@pytest.fixture
def access_token(api_client, auth_user):
    response = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": auth_user.username,
            "password": "testpassword123",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    return response.data["access"]


@pytest.mark.django_db
def test_login_with_valid_credentials(api_client, auth_user):
    response = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": auth_user.username,
            "password": "testpassword123",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_login_with_invalid_password(api_client, auth_user):
    response = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": auth_user.username,
            "password": "wrongpassword",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_refresh_with_valid_token(api_client, auth_user):
    login_response = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": auth_user.username,
            "password": "testpassword123",
        },
    )

    refresh_token = login_response.data["refresh"]

    response = api_client.post(
        reverse("token_refresh"),
        {"refresh": refresh_token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data


@pytest.mark.django_db
def test_refresh_with_invalid_token(api_client):
    response = api_client.post(
        reverse("token_refresh"),
        {"refresh": "invalid-token"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_access_protected_endpoint_without_token(api_client):
    response = api_client.get(
        reverse("user_me")
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_access_protected_endpoint_with_valid_token(
    api_client, access_token
):
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    response = api_client.get(
        reverse("user_me")
    )

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_me_returns_is_staff_true_for_admin(api_client, access_token):
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    response = api_client.get(
        reverse("user_me")
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["is_staff"] is True


@pytest.mark.django_db
def test_me_returns_is_staff_false_for_normal_user(
    api_client, django_user_model
):
    django_user_model.objects.create_user(
        username="normal_user",
        password="testpassword123",
    )
    token = api_client.post(
        reverse("token_obtain_pair"),
        {
            "username": "normal_user",
            "password": "testpassword123",
        },
    ).data["access"]
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {token}"
    )

    response = api_client.get(
        reverse("user_me")
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["is_staff"] is False
