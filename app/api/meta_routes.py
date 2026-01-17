"""Metadata endpoint for UI dropdowns (read-only).

Provides distinct values and ranges from Car data.
"""
from flask import Blueprint, jsonify

from ..extensions import db
from ..models import Car

bp = Blueprint('meta', __name__)


@bp.route('/meta/options', methods=['GET'])
def get_options():
    """GET /api/v1/meta/options — Metadata for UI dropdowns.

    Returns:
        {
            "bodyTypes": [...],
            "engineTypes": [...],
            "minPrice": number | null,
            "maxPrice": number | null,
            "yearRange": { "min": number, "max": number } | null
        }
    """
    # Query distinct body types
    body_types_query = db.session.query(Car.body_type).distinct().all()
    body_types = sorted([bt[0] for bt in body_types_query if bt[0]])

    # Query distinct engine types
    engine_types_query = db.session.query(Car.engine_type).distinct().all()
    engine_types = sorted([et[0] for et in engine_types_query if et[0]])

    # Year range
    year_min = db.session.query(db.func.min(Car.year)).scalar()
    year_max = db.session.query(db.func.max(Car.year)).scalar()
    year_range = None
    if year_min is not None and year_max is not None:
        year_range = {'min': year_min, 'max': year_max}

    # Price range
    min_price = db.session.query(db.func.min(Car.price)).scalar()
    max_price = db.session.query(db.func.max(Car.price)).scalar()

    return jsonify({
        'bodyTypes': body_types,
        'engineTypes': engine_types,
        'minPrice': min_price,
        'maxPrice': max_price,
        'yearRange': year_range,
    }), 200


__all__ = ['bp']
