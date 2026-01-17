"""Errors package.

Exports error classes and handler registration functions.
"""
from .base import (
    APIError,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ConflictError,
    ExternalServiceError,
    InternalServerError,
)
from .handlers import init_error_handlers

__all__ = [
    "APIError",
    "ValidationError",
    "AuthenticationError",
    "AuthorizationError",
    "NotFoundError",
    "ConflictError",
    "ExternalServiceError",
    "InternalServerError",
    "init_error_handlers",
]
