"""Car resource endpoints (read-only).

Provides listing and detail retrieval for persistent Car records.
"""
from flask import Blueprint, jsonify, request

from ..errors import ValidationError, NotFoundError
from ..repositories import CarRepository

bp = Blueprint('cars', __name__)

# Maximum limit for list endpoint
MAX_LIMIT = 200
DEFAULT_LIMIT = 50


def _car_summary(car) -> dict:
    """Convert a Car to a summary dict."""
    return {
        'id': car.id,
        'brand': car.brand,
        'model': car.model,
        'year': car.year,
        'price': car.price,
        'bodyType': car.body_type,
        'engineType': car.engine_type,
    }


def _car_detail(car) -> dict:
    """Convert a Car to a full detail dict including nested data."""
    detail = {
        'id': car.id,
        'brand': car.brand,
        'model': car.model,
        'year': car.year,
        'price': car.price,
        'bodyType': car.body_type,
        'engineType': car.engine_type,
        'horsepower': car.horsepower,
        'torque': car.torque,
        'performanceData': None,
        'safetyData': None,
    }

    if car.performance_data:
        detail['performanceData'] = {
            'acceleration': car.performance_data.acceleration,
            'topSpeed': car.performance_data.top_speed,
            'fuelConsumption': car.performance_data.fuel_consumption,
        }

    if car.safety_data:
        detail['safetyData'] = {
            'overallRating': car.safety_data.overall_rating,
            'frontalRating': car.safety_data.frontal_rating,
            'sideRating': car.safety_data.side_rating,
            'rolloverRating': car.safety_data.rollover_rating,
            'source': car.safety_data.source,
            'fetchedAt': (
                car.safety_data.fetched_at.isoformat()
                if car.safety_data.fetched_at
                else None
            ),
        }

    return detail


@bp.route('/cars', methods=['GET'])
def list_cars():
    """GET /api/v1/cars — List car summaries with pagination and optional sorting."""
    try:
        limit = int(request.args.get('limit', DEFAULT_LIMIT))
        offset = int(request.args.get('offset', 0))
    except ValueError:
        raise ValidationError("invalid_pagination_params", "Limit and offset must be integers")

    if limit < 1 or limit > MAX_LIMIT:
        limit = min(max(limit, 1), MAX_LIMIT)
    if offset < 0:
        offset = 0

    # Handle optional sorting parameters
    sort_by = request.args.get('sortBy')
    order = request.args.get('order')

    # Validate sorting parameters if provided
    if sort_by is not None or order is not None:
        valid_sort_by = ['price']
        valid_order = ['asc', 'desc']
        
        if sort_by is not None and sort_by not in valid_sort_by:
            raise ValidationError("invalid_sort_params", "sortBy must be 'price' and order must be 'asc' or 'desc'")
        if order is not None and order not in valid_order:
            raise ValidationError("invalid_sort_params", "sortBy must be 'price' and order must be 'asc' or 'desc'")

    repo = CarRepository()
    all_cars = repo.get_all(sort_by=sort_by, order=order or 'asc')
    paginated = all_cars[offset:offset + limit]

    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(all_cars),
        'limit': limit,
        'offset': offset,
    }), 200


@bp.route('/cars/<int:car_id>', methods=['GET'])
def get_car(car_id: int):
    """GET /api/v1/cars/{id} — Full car details."""
    repo = CarRepository()
    car = repo.get_by_id(car_id)

    if not car:
        raise NotFoundError("car_not_found", "Car not found")

    return jsonify(_car_detail(car)), 200


__all__ = ['bp']
