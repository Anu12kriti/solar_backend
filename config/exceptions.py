import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

logger = logging.getLogger('django')

def custom_exception_handler(exc, context):
    """
    Centralized custom DRF exception handler.
    Logs unhandled exceptions and standardizes API error responses.
    """
    # Call DRF's default exception handler first to get the standard response response
    response = exception_handler(exc, context)

    view_name = context['view'].__class__.__name__ if 'view' in context else 'UnknownView'
    request = context.get('request')
    path = request.path if request else 'UnknownPath'

    if response is not None:
        custom_data = {
            "success": False,
            "status_code": response.status_code,
            "error": exc.__class__.__name__,
            "details": response.data,
            "timestamp": timezone.now().isoformat(),
            "path": path,
        }
        logger.warning(
            f"API Warning [{response.status_code}] in {view_name} at {path}: {exc}"
        )
        response.data = custom_data
    else:
        # Handle unhandled Python exceptions (500 Internal Server Error)
        logger.error(
            f"Unhandled Exception in {view_name} at {path}: {exc}",
            exc_info=True
        )
        custom_data = {
            "success": False,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "error": "InternalServerError",
            "details": "An unexpected server error occurred. Please contact administrator.",
            "timestamp": timezone.now().isoformat(),
            "path": path,
        }
        response = Response(custom_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response
