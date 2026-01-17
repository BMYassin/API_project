"""Global Error Handlers.

Registers Flask error handlers for consistent JSON error responses.
Handles APIError subclasses, JWT errors, and unexpected exceptions.
"""
from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .base import APIError, InternalServerError, AuthenticationError


def register_error_handlers(app: Flask) -> None:
    """Register all error handlers with the Flask application.
    
    Args:
        app: The Flask application instance.
    """

    @app.errorhandler(APIError)
    def handle_api_error(error: APIError):
        """Handle all APIError subclasses."""
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        """Handle Werkzeug HTTP exceptions (404, 405, etc.)."""
        response = jsonify({
            "error": error.name.lower().replace(" ", "_"),
            "message": error.description or str(error),
        })
        response.status_code = error.code
        return response

    @app.errorhandler(Exception)
    def handle_unexpected_exception(error: Exception):
        """Catch-all handler for unexpected exceptions.
        
        Converts any unhandled exception into a safe 500 response.
        Never leaks internal details.
        """
        # Convert to InternalServerError for consistent response
        internal_error = InternalServerError()
        response = jsonify(internal_error.to_dict())
        response.status_code = internal_error.status_code
        return response


def register_jwt_error_handlers(app: Flask) -> None:
    """Register JWT-specific error handlers.
    
    Args:
        app: The Flask application instance.
    """
    from flask_jwt_extended import JWTManager

    jwt = app.extensions.get("flask-jwt-extended")
    if not jwt:
        return

    @jwt.unauthorized_loader
    def handle_missing_token(reason: str):
        """Handle requests missing a JWT token."""
        error = AuthenticationError(
            error_code="missing_token",
            message="Authentication token required",
        )
        return jsonify(error.to_dict()), error.status_code

    @jwt.invalid_token_loader
    def handle_invalid_token(reason: str):
        """Handle invalid JWT tokens."""
        error = AuthenticationError(
            error_code="invalid_token",
            message="Invalid authentication token",
        )
        return jsonify(error.to_dict()), error.status_code

    @jwt.expired_token_loader
    def handle_expired_token(jwt_header, jwt_payload):
        """Handle expired JWT tokens."""
        error = AuthenticationError(
            error_code="token_expired",
            message="Authentication token has expired",
        )
        return jsonify(error.to_dict()), error.status_code

    @jwt.revoked_token_loader
    def handle_revoked_token(jwt_header, jwt_payload):
        """Handle revoked JWT tokens."""
        error = AuthenticationError(
            error_code="token_revoked",
            message="Authentication token has been revoked",
        )
        return jsonify(error.to_dict()), error.status_code

    @jwt.needs_fresh_token_loader
    def handle_needs_fresh_token(jwt_header, jwt_payload):
        """Handle requests requiring a fresh token."""
        error = AuthenticationError(
            error_code="fresh_token_required",
            message="Fresh authentication token required",
        )
        return jsonify(error.to_dict()), error.status_code


def init_error_handlers(app: Flask) -> None:
    """Initialize all error handlers for the application.
    
    Args:
        app: The Flask application instance.
    """
    register_error_handlers(app)
    register_jwt_error_handlers(app)


__all__ = [
    "register_error_handlers",
    "register_jwt_error_handlers",
    "init_error_handlers",
]
