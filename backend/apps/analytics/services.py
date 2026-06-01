"""
Analytics service layer.
record_click() is called from a background thread — must be safe to call
outside request/response cycle.
"""
import logging

import requests
from django.conf import settings
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

try:
    import user_agents
except ImportError:
    user_agents = None

from core.cache import CacheKeys, cache_delete, cache_get, cache_set
from apps.analytics.models import ClickEvent
from apps.urls_app.models import ShortURL

logger = logging.getLogger(__name__)


def record_click(url_obj: ShortURL, request) -> None:
    """
    Persists a ClickEvent. Designed to run in a background thread.
    Extracts IP, browser, device, and optionally resolves country via ip-api.com.
    """
    try:
        ip = _get_client_ip(request)
        ua_string = request.META.get("HTTP_USER_AGENT", "")
        browser, device_type = _parse_user_agent(ua_string)
        country = _resolve_country(ip)

        ClickEvent.objects.create(
            url=url_obj,
            ip_address=ip,
            user_agent=ua_string[:1000],
            country=country,
            browser=browser,
            device_type=device_type,
        )

        # Invalidate analytics caches so next read is fresh
        cache_delete(CacheKeys.analytics(str(url_obj.id)))
        cache_delete(CacheKeys.TOP_URLS)

    except Exception:
        logger.exception("Failed to record click for URL %s", url_obj.short_code)


def _get_client_ip(request) -> str | None:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _parse_user_agent(ua_string: str) -> tuple[str, str]:
    if not user_agents or not ua_string:
        return "", ""
    try:
        ua = user_agents.parse(ua_string)
        browser = ua.browser.family or ""
        if ua.is_mobile:
            device = "mobile"
        elif ua.is_tablet:
            device = "tablet"
        else:
            device = "desktop"
        return browser, device
    except Exception:
        return "", ""


def _resolve_country(ip: str | None) -> str:
    if not ip or ip in ("127.0.0.1", "::1"):
        return ""
    try:
        response = requests.get(
            f"{settings.GEOIP_API_URL}/{ip}",
            timeout=1.5,
        )
        if response.ok:
            return response.json().get("country", "")
    except Exception:
        pass
    return ""


def get_url_analytics(url_id: str) -> dict:
    """
    Returns aggregated analytics for a single URL.
    Cached for 5 minutes.
    """
    cache_key = CacheKeys.analytics(url_id)
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    try:
        url = ShortURL.objects.get(pk=url_id)
    except ShortURL.DoesNotExist:
        return {}

    qs = ClickEvent.objects.filter(url=url)

    total_clicks = qs.count()
    last_accessed = qs.order_by("-clicked_at").values_list("clicked_at", flat=True).first()

    daily_clicks = list(
        qs.annotate(date=TruncDate("clicked_at"))
        .values("date")
        .annotate(count=Count("id"))
        .order_by("date")
        .values("date", "count")
    )
    # Convert date objects to strings for JSON serialization
    daily_clicks = [{"date": str(d["date"]), "count": d["count"]} for d in daily_clicks]

    browsers = list(
        qs.exclude(browser="")
        .values("browser")
        .annotate(count=Count("id"))
        .order_by("-count")[:5]
    )

    devices = list(
        qs.exclude(device_type="")
        .values("device_type")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    countries = list(
        qs.exclude(country="")
        .values("country")
        .annotate(count=Count("id"))
        .order_by("-count")[:10]
    )

    result = {
        "url_id": url_id,
        "short_code": url.short_code,
        "original_url": url.original_url,
        "total_clicks": total_clicks,
        "last_accessed": last_accessed.isoformat() if last_accessed else None,
        "daily_clicks": daily_clicks,
        "browsers": browsers,
        "devices": devices,
        "countries": countries,
    }

    cache_set(cache_key, result, timeout=300)  # 5 minutes
    return result


def get_top_urls(user, limit: int = 10) -> list:
    """
    Top N URLs by click count for a user.
    Cached for 10 minutes.
    """
    cache_key = f"{CacheKeys.TOP_URLS}:user:{user.id}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    qs = (
        ShortURL.objects.filter(user=user)
        .annotate(click_count=Count("click_events"))
        .order_by("-click_count")[:limit]
        .values("id", "short_code", "original_url", "click_count", "is_active", "created_at")
    )

    result = [
        {
            **item,
            "id": str(item["id"]),
            "created_at": item["created_at"].isoformat(),
        }
        for item in qs
    ]

    cache_set(cache_key, result, timeout=600)  # 10 minutes
    return result
