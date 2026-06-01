"""
Cache utilities.
All cache key construction lives here — no magic strings scattered across the codebase.
The cache backend is configured with IGNORE_EXCEPTIONS=True so any Redis failure
silently falls back to the database.
"""
import logging
from typing import Any

from django.core.cache import cache

logger = logging.getLogger(__name__)


class CacheKeys:
    """Centralised cache key namespacing."""

    TOP_URLS = "top_urls"

    @staticmethod
    def url_lookup(short_code: str) -> str:
        return f"url_lookup:{short_code}"

    @staticmethod
    def analytics(url_id: str) -> str:
        return f"analytics:{url_id}"


def cache_get(key: str) -> Any:
    try:
        return cache.get(key)
    except Exception:
        logger.warning("Redis cache GET failed for key: %s", key)
        return None


def cache_set(key: str, value: Any, timeout: int = 3600) -> bool:
    try:
        cache.set(key, value, timeout=timeout)
        return True
    except Exception:
        logger.warning("Redis cache SET failed for key: %s", key)
        return False


def cache_delete(key: str) -> bool:
    try:
        cache.delete(key)
        return True
    except Exception:
        logger.warning("Redis cache DELETE failed for key: %s", key)
        return False
