"""Admin analytics routes blueprint.

JWT-protected admin endpoints for analytical overview of vehicle dataset.
Mount at /api/v1/admin
"""
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..errors import AuthorizationError
from ..extensions import db
from ..models import Administrator
from ..services.admin_analytics_service import AdminAnalyticsService

bp = Blueprint('admin_analytics', __name__, url_prefix='/api/v1/admin')


def _require_admin():
    """Verify the current JWT identity is a valid Administrator.

    Raises:
        AuthorizationError: If not a valid administrator.
    """
    identity = get_jwt_identity()
    if not identity:
        raise AuthorizationError("admin_required", "Administrator access required")
    try:
        admin_id = int(identity)
    except (TypeError, ValueError):
        raise AuthorizationError("admin_required", "Administrator access required")
    admin = db.session.get(Administrator, admin_id)
    if not admin:
        raise AuthorizationError("admin_required", "Administrator access required")
    return admin


@bp.route('/overview', methods=['GET'])
@jwt_required()
def get_overview():
    """GET /api/v1/admin/overview — Get analytical overview of vehicle dataset.

    Requires JWT authentication (admin only).

    Returns:
        {
            "datasetOverview": {
                "totalVehicles": <int>,
                "byBodyType": { "<type>": <count> },
                "byEngineType": { "<type>": <count> }
            },
            "scoreStatistics": {
                "performance": { "min": <int>, "max": <int>, "avg": <int> },
                "safety": { "min": <int>, "max": <int>, "avg": <int> },
                "total": { "min": <int>, "max": <int>, "avg": <int> }
            },
            "scoreDistributions": {
                "performance": {
                    "0-20": <count>,
                    "21-40": <count>,
                    "41-60": <count>,
                    "61-80": <count>,
                    "81-100": <count>
                }
            },
            "extremes": {
                "topCars": [ { "id": ..., "brand": "...", "model": "...", "year": ... } ],
                "bottomCars": [ { "id": ..., "brand": "...", "model": "...", "year": ... } ]
            }
        }
    """
    _require_admin()

    service = AdminAnalyticsService()
    overview = service.get_overview()

    return jsonify(overview), 200


__all__ = ['bp']
