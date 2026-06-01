"""
Redirect view — the hot path for GET /{short_code}.

This is the most latency-sensitive endpoint in the system.
Flow: Redis lookup → 302 redirect, async click recording.
On cache miss: PostgreSQL → 302 redirect, cache warm, async click recording.
On invalid/expired: 404.
"""
import logging
import threading

from django.http import HttpResponseNotFound, HttpResponsePermanentRedirect
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import permissions

from core.throttling import RedirectThrottle
from .services import get_url_for_redirect
from apps.analytics.services import record_click

logger = logging.getLogger(__name__)


class RedirectView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [RedirectThrottle]

    def get(self, request, short_code: str):
        url_obj = get_url_for_redirect(short_code)

        if url_obj is None:
            return Response({"detail": "URL not found or has expired."}, status=404)

        # Fire-and-forget click recording — don't block the redirect
        threading.Thread(
            target=record_click,
            args=(url_obj, request),
            daemon=True,
        ).start()

        return HttpResponsePermanentRedirect(url_obj.original_url)
