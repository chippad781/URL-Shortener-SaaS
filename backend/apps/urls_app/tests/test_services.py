import pytest
from django.contrib.auth import get_user_model
from unittest.mock import patch, MagicMock

from apps.urls_app.services import (
    create_short_url,
    delete_short_url,
    generate_short_code,
    get_url_for_redirect,
    update_short_url,
)
from apps.urls_app.models import ShortURL
from apps.urls_app.tests.factories import ShortURLFactory, UserFactory

User = get_user_model()


@pytest.mark.django_db
class TestGenerateShortCode:
    def test_generates_seven_char_code(self):
        code = generate_short_code()
        assert len(code) == 7

    def test_generates_unique_codes(self):
        codes = {generate_short_code() for _ in range(100)}
        assert len(codes) > 90  # Very unlikely to have 10+ collisions


@pytest.mark.django_db
class TestCreateShortURL:
    def test_creates_url_with_auto_code(self):
        user = UserFactory()
        url = create_short_url(user, "https://example.com")
        assert url.pk is not None
        assert len(url.short_code) == 7
        assert url.is_custom_alias is False

    def test_creates_url_with_custom_alias(self):
        user = UserFactory()
        url = create_short_url(user, "https://example.com", custom_alias="mylink")
        assert url.short_code == "mylink"
        assert url.is_custom_alias is True

    def test_raises_on_duplicate_alias(self):
        user = UserFactory()
        ShortURLFactory(user=user, short_code="taken")
        with pytest.raises(ValueError, match="taken"):
            create_short_url(user, "https://example.com", custom_alias="taken")

    def test_creates_url_with_expiry(self):
        from django.utils import timezone
        from datetime import timedelta

        user = UserFactory()
        expires = timezone.now() + timedelta(days=7)
        url = create_short_url(user, "https://example.com", expires_at=expires)
        assert url.expires_at == expires


@pytest.mark.django_db
class TestGetURLForRedirect:
    @patch("apps.urls_app.services.cache_get", return_value=None)
    @patch("apps.urls_app.services.cache_set")
    def test_returns_active_url(self, mock_set, mock_get):
        url = ShortURLFactory()
        result = get_url_for_redirect(url.short_code)
        assert result is not None
        assert result.pk == url.pk

    @patch("apps.urls_app.services.cache_get", return_value=None)
    @patch("apps.urls_app.services.cache_set")
    def test_returns_none_for_inactive(self, mock_set, mock_get):
        url = ShortURLFactory(is_active=False)
        result = get_url_for_redirect(url.short_code)
        assert result is None

    @patch("apps.urls_app.services.cache_get", return_value=None)
    @patch("apps.urls_app.services.cache_set")
    def test_returns_none_for_nonexistent(self, mock_set, mock_get):
        result = get_url_for_redirect("notexist")
        assert result is None

    def test_returns_url_from_cache(self):
        url = ShortURLFactory()
        with patch("apps.urls_app.services.cache_get", return_value=url.original_url):
            result = get_url_for_redirect(url.short_code)
            assert result is not None


@pytest.mark.django_db
class TestUpdateShortURL:
    def test_updates_original_url(self):
        url = ShortURLFactory()
        updated = update_short_url(url, original_url="https://new.example.com")
        assert updated.original_url == "https://new.example.com"

    def test_updates_is_active(self):
        url = ShortURLFactory(is_active=True)
        updated = update_short_url(url, is_active=False)
        assert updated.is_active is False

    def test_raises_on_alias_conflict(self):
        user = UserFactory()
        ShortURLFactory(user=user, short_code="occupied")
        url = ShortURLFactory(user=user)
        with pytest.raises(ValueError, match="occupied"):
            update_short_url(url, custom_alias="occupied")


@pytest.mark.django_db
class TestDeleteShortURL:
    def test_deletes_url(self):
        url = ShortURLFactory()
        pk = url.pk
        delete_short_url(url)
        assert not ShortURL.objects.filter(pk=pk).exists()
