import logging

from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Wraps DRF's default exception handler to ensure all errors have
    a consistent JSON shape: {"detail": "...", "code": "..."}
    """
    response = exception_handler(exc, context)

    if response is not None:
        # Normalise the detail field
        if isinstance(response.data, dict) and "detail" not in response.data:
            response.data = {"detail": response.data}
        return response

    # Handle Django exceptions not caught by DRF
    if isinstance(exc, Http404):
        return Response(
            {"detail": "Not found.", "code": "not_found"},
            status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, PermissionDenied):
        return Response(
            {"detail": "Permission denied.", "code": "permission_denied"},
            status=status.HTTP_403_FORBIDDEN,
        )

    if isinstance(exc, ValidationError):
        return Response(
            {"detail": exc.message, "code": "validation_error"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Unhandled server errors
    logger.exception("Unhandled exception in view: %s", exc)
    return Response(
        {"detail": "Internal server error.", "code": "server_error"},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
