"""Application factory for the Academic Demo API.

Creates and configures the Flask application using the centralized
`Config` class, initializes extensions and the database. No routes
or business logic are registered at this stage.
"""
import os
from flask import Flask
from typing import Optional

from .config import Config
from .database import init_db
from .extensions import jwt


# Track whether bootstrap has already run in this process
_bootstrap_done = False


def _bootstrap_default_admin(app: Flask) -> None:
    """Create a default admin if none exists. Silent and idempotent."""
    global _bootstrap_done
    if _bootstrap_done:
        return
    _bootstrap_done = True

    with app.app_context():
        try:
            from .extensions import db
            from .models import Administrator
            from .services.auth_service import AuthService

            # Check if any admin already exists
            existing = db.session.query(Administrator).first()
            if existing:
                return  # Admin already exists, nothing to do

            # Read credentials from config/environment with safe defaults
            username = app.config.get('ADMIN_USERNAME') or os.environ.get('ADMIN_USERNAME', 'admin')
            email = app.config.get('ADMIN_EMAIL') or os.environ.get('ADMIN_EMAIL', 'admin@example.com')
            password = app.config.get('ADMIN_PASSWORD') or os.environ.get('ADMIN_PASSWORD', 'admin123')

            service = AuthService()
            service.register_admin(username=username, email=email, password=password, creator_admin_id=None)
        except Exception:
            # Silently ignore errors (admin may already exist, DB issues handled elsewhere)
            pass




def create_app(config_object: Optional[object] = None) -> Flask:
		"""Create and configure the Flask application.

		- Load configuration from `Config` (unless another object is
			provided for testing).
		- Initialize extensions and the database.
		"""
		app = Flask(__name__)
		app.config.from_object(config_object or Config)

		# Initialize JWT and database (ensure models are imported so tables are created)
		# Import models package so SQLAlchemy metadata is registered before create_all()
		from . import models  # noqa: F401

		jwt.init_app(app)

		# Register global error handlers (must be done early, after JWT init)
		from .errors import init_error_handlers
		init_error_handlers(app)

		# register JWT token-in-blocklist callback to check revocation
		from .repositories import RevokedTokenRepository

		revoked_repo = RevokedTokenRepository()

		@jwt.token_in_blocklist_loader
		def check_if_token_revoked(jwt_header, jwt_payload):
			jti = jwt_payload.get('jti')
			return revoked_repo.is_revoked(jti)

		init_db(app)

		# register auth blueprint
		from .api.auth_routes import bp as auth_bp
		app.register_blueprint(auth_bp)

		# register public API blueprints with /api/v1 prefix
		from .api import (
			cars_bp,
			evaluation_bp,
			comparison_bp,
			filter_bp,
			meta_bp,
			admin_analytics_bp,
			image_proxy_bp,
		)
		app.register_blueprint(cars_bp, url_prefix='/api/v1')
		app.register_blueprint(evaluation_bp, url_prefix='/api/v1')
		app.register_blueprint(comparison_bp, url_prefix='/api/v1')
		app.register_blueprint(filter_bp, url_prefix='/api/v1')
		app.register_blueprint(meta_bp, url_prefix='/api/v1')
		app.register_blueprint(image_proxy_bp, url_prefix='/api/v1')
		# register admin analytics blueprint (already has /api/v1/admin prefix)
		app.register_blueprint(admin_analytics_bp)

		# register admin-only car CRUD blueprint
		from .api.car_admin_routes import bp as car_admin_bp
		app.register_blueprint(car_admin_bp, url_prefix='/api/v1/cars/admin')

		# register public UI blueprint
		from .ui import public_bp
		app.register_blueprint(public_bp)

		# register admin console UI blueprint
		from .ui import admin_bp
		app.register_blueprint(admin_bp)

		# Bootstrap default admin once per process (skip in testing mode)
		if not app.testing:
			# In debug mode with reloader, only run in the reloader child process
			if app.debug:
				if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
					_bootstrap_default_admin(app)
			else:
				_bootstrap_default_admin(app)

		return app


__all__ = ['create_app']
