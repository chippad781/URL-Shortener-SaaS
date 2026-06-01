import logging

from django.db.models import Count
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response

from core.throttling import URLCreateThrottle
from .models import ShortURL
from .serializers import ShortURLCreateSerializer, ShortURLSerializer, ShortURLUpdateSerializer
from .services import create_short_url, delete_short_url, update_short_url

logger = logging.getLogger(__name__)


class ShortURLViewSet(viewsets.ViewSet):
    """
    ViewSet for URL CRUD.
    All endpoints require authentication.
    Ownership is validated on every write operation.
    """

    permission_classes = [permissions.IsAuthenticated]

    def _get_user_url(self, pk):
        try:
            return ShortURL.objects.get(pk=pk, user=self.request.user)
        except ShortURL.DoesNotExist:
            return None

    def list(self, request):
        """GET /api/v1/urls/ — paginated, filterable by is_active"""
        qs = (
            ShortURL.objects.filter(user=request.user)
            .annotate(click_count=Count("click_events"))
            .order_by("-created_at")
        )

        is_active = request.query_params.get("is_active")
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")

        page = self.paginate_queryset(qs, request)
        serializer = ShortURLSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def create(self, request):
        """POST /api/v1/urls/ — rate limited"""
        serializer = ShortURLCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            url = create_short_url(
                user=request.user,
                original_url=data["original_url"],
                custom_alias=data.get("custom_alias") or None,
                expires_at=data.get("expires_at"),
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            ShortURLSerializer(url).data,
            status=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, pk=None):
        """GET /api/v1/urls/{id}/"""
        url = self._get_user_url(pk)
        if not url:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        url.click_count = url.click_events.count()
        return Response(ShortURLSerializer(url).data)

    def update(self, request, pk=None):
        """PUT /api/v1/urls/{id}/"""
        url = self._get_user_url(pk)
        if not url:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ShortURLUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            url = update_short_url(url, **serializer.validated_data)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        url.click_count = url.click_events.count()
        return Response(ShortURLSerializer(url).data)

    def destroy(self, request, pk=None):
        """DELETE /api/v1/urls/{id}/"""
        url = self._get_user_url(pk)
        if not url:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        delete_short_url(url)
        return Response(status=status.HTTP_204_NO_CONTENT)

    # Wire up pagination helpers (ViewSet doesn't inherit them by default)
    @property
    def paginator(self):
        if not hasattr(self, "_paginator"):
            from core.pagination import StandardResultsPagination
            self._paginator = StandardResultsPagination()
        return self._paginator

    def paginate_queryset(self, queryset, request):
        return self.paginator.paginate_queryset(queryset, request, view=self)

    def get_paginated_response(self, data):
        return self.paginator.get_paginated_response(data)

    def get_throttles(self):
        if self.action == "create":
            return [URLCreateThrottle()]
        return super().get_throttles()
