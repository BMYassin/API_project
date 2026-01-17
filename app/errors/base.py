"""API Error Hierarchy.

Defines structured, semantic exceptions for the API.
All API errors inherit from APIError and map to specific HTTP status codes.
"""
from typing import Optional


class APIError(Exception):
    """Base class for all API errors.
    
    Attributes:
        status_code: HTTP status code to return.
        error_code: Stable string identifier for the error type.
        message: Human-readable error description.
    """
    status_code: int = 500
    error_code: str = "api_error"
    message: str = "An error occurred"

    def __init__(
        self,
        error_code: Optional[str] = None,
        message: Optional[str] = None,
        status_code: Optional[int] = None,
    ):
        """Initialize the API error.
        
        Args:
            error_code: Override the default error code.
            message: Override the default message.
            status_code: Override the default HTTP status code.
        """
        if error_code is not None:
            self.error_code = error_code
        if message is not None:
            self.message = message
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """Convert error to JSON-serializable dictionary."""
        return {
            "error": self.error_code,
            "message": self.message,
        }


class ValidationError(APIError):
    """400 Bad Request — Missing or invalid request data."""
    status_code = 400
    error_code = "validation_error"
    message = "Invalid request data"


class AuthenticationError(APIError):
    """401 Unauthorized — Missing or invalid authentication."""
    status_code = 401
    error_code = "authentication_error"
    message = "Authentication required"


class AuthorizationError(APIError):
    """403 Forbidden — Insufficient privileges."""
    status_code = 403
    error_code = "authorization_error"
    message = "Insufficient privileges"


class NotFoundError(APIError):
    """404 Not Found — Resource not found."""
    status_code = 404
    error_code = "not_found"
    message = "Resource not found"


class ConflictError(APIError):
    """409 Conflict — Duplicate or state conflict."""
    status_code = 409
    error_code = "conflict"
    message = "Resource conflict"


class ExternalServiceError(APIError):
    """502 Bad Gateway — External API failure."""
    status_code = 502
    error_code = "external_service_error"
    message = "External service unavailable"


class InternalServerError(APIError):
    """500 Internal Server Error — Unexpected system failure."""
    status_code = 500
    error_code = "internal_server_error"
    message = "An unexpected error occurred"


__all__ = [
    "APIError",
    "ValidationError",
    "AuthenticationError",
    "AuthorizationError",
    "NotFoundError",
    "ConflictError",
    "ExternalServiceError",
    "InternalServerError",
]
