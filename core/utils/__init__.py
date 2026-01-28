"""
Custom Exception Handler for REST Framework
Provides consistent error responses across the API
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns a consistent error format.
    
    Format:
    {
        "error": True,
        "message": "Error message",
        "details": {...},
        "status_code": 400
    }
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        # Customize the error response
        error_response = {
            'error': True,
            'message': str(exc),
            'details': response.data,
            'status_code': response.status_code
        }
        
        # Log the error
        logger.error(
            f"API Error: {str(exc)} | View: {context.get('view').__class__.__name__} | "
            f"Status: {response.status_code}"
        )
        
        response.data = error_response
    else:
        # Handle unexpected exceptions
        logger.critical(f"Unexpected error: {str(exc)} | Context: {context}")
        error_response = {
            'error': True,
            'message': 'An unexpected error occurred',
            'details': str(exc),
            'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR
        }
        response = Response(error_response, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return response
