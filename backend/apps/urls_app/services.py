"""
URL service layer.
All business logic lives here — views just call services and return responses.
This makes the logic testable in isolation without HTTP overhead.
"""
import logging
import secrets
import string

from django.db import IntegrityError

from core.cache import CacheKeys, cache_delete, cache_get, cache_set

from .models import ShortURL

logger = logging.getLogger(__name__)

SHORT_CODE_ALPHABET = string.ascii_letters + string.digits
SHORT_CODE_LENGTH = 7
MAX_GENERATION_RETRIES = 5


def generate_short_code() -> str:
    """Generates a cryptographically random URL-safe short code."""
    return "".join(secrets.choice(SHORT_CODE_ALPHABET) for _ in range(SHORT_CODE_LENGTH))


def create_short_url(user, original_url: str, custom_alias: str = None, expires_at=None) -> ShortURL:
    """
    Creates a ShortURL record.
    - custom_alias: validated for uniqueness before insert.
    - No alias: auto-generates with collision retry.
    """
    if custom_alias:
        if ShortURL.objects.filter(short_code=custom_alias).exists():
            raise ValueError(f"Alias '{custom_alias}' is already taken.")
        short_code = custom_alias
        is_custom = True
    else:
        short_code = _generate_unique_code()
        is_custom = False

    url = ShortURL.objects.create(
        user=user,
        original_url=original_url,
        short_code=short_code,
        is_custom_alias=is_custom,
        expires_at=expires_at,
    )
    logger.info("Created short URL %s for user %s", short_code, user.id)
    return url


def _generate_unique_code() -> str:
    for attempt in range(MAX_GENERATION_RETRIES):
        code = generate_short_code()
        if not ShortURL.objects.filter(short_code=code).exists():
            return code
        logger.warning("Short code collision on attempt %d: %s", attempt + 1, code)
    raise RuntimeError("Failed to generate a unique short code after retries.")


def get_url_for_redirect(short_code: str) -> ShortURL | None:
    """
    Resolves a short code to a ShortURL.
    Redis-first with transparent PostgreSQL fallback.
    Returns None if not found, expired, or disabled.
    """
    cache_key = CacheKeys.url_lookup(short_code)
    cached = cache_get(cache_key)

    if cached is not None:
        if cached == "__disabled__":
            return None
        # Re-fetch from DB to get the full object (we store minimal data in cache)
        try:
            url = ShortURL.objects.get(short_code=short_code)
            return url if url.is_accessible else None
        except ShortURL.DoesNotExist:
            return None

    # Cache miss — hit the database
    try:
        url = ShortURL.objects.get(short_code=short_code)
    except ShortURL.DoesNotExist:
        cache_set(cache_key, "__disabled__", timeout=300)
        return None

    if not url.is_accessible:
        cache_set(cache_key, "__disabled__", timeout=300)
        return None

    cache_set(cache_key, url.original_url, timeout=86400)  # 24h
    return url


def update_short_url(url: ShortURL, **fields) -> ShortURL:
    """Updates allowed fields and invalidates cache."""
    allowed = {"original_url", "is_active", "expires_at"}
    custom_alias = fields.pop("custom_alias", None)

    for field, value in fields.items():
        if field in allowed:
            setattr(url, field, value)

    if custom_alias is not None and custom_alias != url.short_code:
        if ShortURL.objects.filter(short_code=custom_alias).exclude(pk=url.pk).exists():
            raise ValueError(f"Alias '{custom_alias}' is already taken.")
        cache_delete(CacheKeys.url_lookup(url.short_code))
        url.short_code = custom_alias
        url.is_custom_alias = True

    url.save()
    cache_delete(CacheKeys.url_lookup(url.short_code))
    logger.info("Updated short URL %s", url.short_code)
    return url


def delete_short_url(url: ShortURL) -> None:
    """Deletes a ShortURL and clears its cache entries."""
    short_code = url.short_code
    cache_delete(CacheKeys.url_lookup(short_code))
    url.delete()
    logger.info("Deleted short URL %s", short_code)
