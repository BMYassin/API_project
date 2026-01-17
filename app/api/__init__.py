"""API package — exposes all route blueprints.

Each route module defines its own Blueprint. This __init__ imports
and re-exports them so that the application factory can register them
with the appropriate URL prefix.
"""
from .cars_routes import bp as cars_bp
from .evaluation_routes import bp as evaluation_bp
from .comparison_routes import bp as comparison_bp
from .filter_routes import bp as filter_bp
from .meta_routes import bp as meta_bp
from .admin_analytics_routes import bp as admin_analytics_bp
from .image_proxy_routes import bp as image_proxy_bp

__all__ = [
    'cars_bp',
    'evaluation_bp',
    'comparison_bp',
    'filter_bp',
    'meta_bp',
    'admin_analytics_bp',
    'image_proxy_bp',
]
