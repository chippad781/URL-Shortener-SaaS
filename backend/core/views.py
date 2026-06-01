from django.db import connection
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.cache import cache_get, cache_set


class HealthCheckView(APIView):
    """GET /api/v1/health/ — public, used by load balancer and deployment checks."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        checks = {}

        # Database check
        try:
            connection.ensure_connection()
            checks["database"] = "ok"
        except Exception as e:
            checks["database"] = f"error: {e}"

        # Redis check
        try:
            cache_set("health_check", "1", timeout=10)
            val = cache_get("health_check")
            checks["redis"] = "ok" if val == "1" else "error: read mismatch"
        except Exception as e:
            checks["redis"] = f"error: {e}"

        all_ok = all(v == "ok" for v in checks.values())
        return Response(
            {"status": "healthy" if all_ok else "degraded", "checks": checks},
            status=status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
        )
