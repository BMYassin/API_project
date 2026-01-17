"""UI blueprints package."""
from .public_routes import bp as public_bp
from .admin_routes import bp as admin_bp

__all__ = ['public_bp', 'admin_bp']
