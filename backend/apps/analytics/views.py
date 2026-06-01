from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.urls_app.models import ShortURL
from .services import get_top_urls, get_url_analytics


class URLAnalyticsView(APIView):
    """GET /api/v1/analytics/{url_id}/ — requires ownership"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, url_id):
        # Verify ownership before returning analytics
        try:
            ShortURL.objects.get(pk=url_id, user=request.user)
        except ShortURL.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        data = get_url_analytics(url_id)
        return Response(data)


class TopURLsView(APIView):
    """GET /api/v1/analytics/top-urls/ — top performing URLs for the current user"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        limit = min(int(request.query_params.get("limit", 10)), 50)
        data = get_top_urls(request.user, limit=limit)
        return Response({"results": data, "count": len(data)})
