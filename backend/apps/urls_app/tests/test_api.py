import pytest
from unittest.mock import patch
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

from apps.urls_app.tests.factories import ShortURLFactory, UserFactory

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client):
    user = UserFactory()
    resp = api_client.post(
        "/api/v1/auth/login",
        {"email": user.email, "password": "TestPass123!"},
        format="json",
    )
    token = resp.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    api_client.user = user
    return api_client


@pytest.mark.django_db
class TestRegistration:
    def test_register_success(self, api_client):
        resp = api_client.post(
            "/api/v1/auth/register",
            {
                "email": "new@example.com",
                "username": "newuser",
                "password": "StrongPass123!",
                "password2": "StrongPass123!",
            },
            format="json",
        )
        assert resp.status_code == 201
        assert "email" in resp.data

    def test_register_duplicate_email(self, api_client):
        user = UserFactory()
        resp = api_client.post(
            "/api/v1/auth/register",
            {
                "email": user.email,
                "username": "other",
                "password": "StrongPass123!",
                "password2": "StrongPass123!",
            },
            format="json",
        )
        assert resp.status_code == 400

    def test_register_password_mismatch(self, api_client):
        resp = api_client.post(
            "/api/v1/auth/register",
            {
                "email": "a@example.com",
                "username": "auser",
                "password": "StrongPass123!",
                "password2": "different",
            },
            format="json",
        )
        assert resp.status_code == 400


@pytest.mark.django_db
class TestLogin:
    def test_login_returns_tokens(self, api_client):
        user = UserFactory()
        resp = api_client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "TestPass123!"},
            format="json",
        )
        assert resp.status_code == 200
        assert "access" in resp.data
        assert "refresh" in resp.data
        assert "user" in resp.data

    def test_login_wrong_password(self, api_client):
        user = UserFactory()
        resp = api_client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "wrongpassword"},
            format="json",
        )
        assert resp.status_code == 401


@pytest.mark.django_db
class TestURLCRUD:
    def test_create_url(self, auth_client):
        resp = auth_client.post(
            "/api/v1/urls/",
            {"original_url": "https://example.com"},
            format="json",
        )
        assert resp.status_code == 201
        assert "short_code" in resp.data
        assert len(resp.data["short_code"]) == 7

    def test_create_url_with_alias(self, auth_client):
        resp = auth_client.post(
            "/api/v1/urls/",
            {"original_url": "https://example.com", "custom_alias": "myalias"},
            format="json",
        )
        assert resp.status_code == 201
        assert resp.data["short_code"] == "myalias"

    def test_create_url_reserved_alias(self, auth_client):
        resp = auth_client.post(
            "/api/v1/urls/",
            {"original_url": "https://example.com", "custom_alias": "api"},
            format="json",
        )
        assert resp.status_code == 400

    def test_list_urls_only_own(self, auth_client):
        ShortURLFactory(user=auth_client.user)
        ShortURLFactory(user=auth_client.user)
        ShortURLFactory()  # belongs to another user

        resp = auth_client.get("/api/v1/urls/")
        assert resp.status_code == 200
        assert resp.data["count"] == 2

    def test_retrieve_own_url(self, auth_client):
        url = ShortURLFactory(user=auth_client.user)
        resp = auth_client.get(f"/api/v1/urls/{url.pk}/")
        assert resp.status_code == 200

    def test_retrieve_other_users_url_returns_404(self, auth_client):
        url = ShortURLFactory()  # different user
        resp = auth_client.get(f"/api/v1/urls/{url.pk}/")
        assert resp.status_code == 404

    def test_update_url(self, auth_client):
        url = ShortURLFactory(user=auth_client.user)
        resp = auth_client.put(
            f"/api/v1/urls/{url.pk}/",
            {"original_url": "https://updated.com"},
            format="json",
        )
        assert resp.status_code == 200
        assert resp.data["original_url"] == "https://updated.com"

    def test_delete_url(self, auth_client):
        url = ShortURLFactory(user=auth_client.user)
        resp = auth_client.delete(f"/api/v1/urls/{url.pk}/")
        assert resp.status_code == 204

    def test_unauthenticated_request_rejected(self, api_client):
        resp = api_client.get("/api/v1/urls/")
        assert resp.status_code == 401


@pytest.mark.django_db
class TestRedirect:
    def test_redirect_active_url(self, api_client):
        from unittest.mock import patch

        url = ShortURLFactory()
        with patch("apps.analytics.services.record_click"):
            resp = api_client.get(f"/{url.short_code}")
        assert resp.status_code in (301, 302)
        assert resp["Location"] == url.original_url

    def test_redirect_inactive_url_returns_404(self, api_client):
        url = ShortURLFactory(is_active=False)
        with patch("apps.analytics.services.record_click"):
            resp = api_client.get(f"/{url.short_code}")
        assert resp.status_code == 404
