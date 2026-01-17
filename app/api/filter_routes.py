"""Filter endpoints (read-only).

Provides explicit filter routes for cars by various criteria.
"""
from flask import Blueprint, jsonify, request

from ..errors import ValidationError
from ..extensions import db
from ..models import Car
from ..repositories import CarRepository
from ..evaluation import EvaluationEngine
from ..comparision.score_aggregator import aggregate_scores
from ..services.safety_data_service import SafetyDataService

bp = Blueprint('filter', __name__)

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


def _parse_pagination(args):
    """Parse and validate pagination params."""
    try:
        limit = int(args.get('limit', DEFAULT_LIMIT))
        offset = int(args.get('offset', 0))
    except ValueError:
        limit, offset = DEFAULT_LIMIT, 0

    limit = min(max(limit, 1), MAX_LIMIT)
    offset = max(offset, 0)
    return limit, offset


def _paginate(items, limit, offset):
    """Slice items for pagination."""
    return items[offset:offset + limit]


# ---------------------------------------------------------------------------
# Price filter
# ---------------------------------------------------------------------------
@bp.route('/cars/filter/price', methods=['GET'])
def filter_by_price():
    """GET /api/v1/cars/filter/price?minPrice=&maxPrice="""
    limit, offset = _parse_pagination(request.args)

    try:
        min_price = request.args.get('minPrice')
        max_price = request.args.get('maxPrice')
        min_price = float(min_price) if min_price else None
        max_price = float(max_price) if max_price else None
    except ValueError:
        raise ValidationError("invalid_price_params", "minPrice and maxPrice must be valid numbers")

    repo = CarRepository()
    cars = repo.get_all()

    # Filter by price range
    filtered = []
    for c in cars:
        if min_price is not None and c.price < min_price:
            continue
        if max_price is not None and c.price > max_price:
            continue
        filtered.append(c)

    paginated = _paginate(filtered, limit, offset)
    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(filtered),
        'limit': limit,
        'offset': offset,
    }), 200


# ---------------------------------------------------------------------------
# Body type filter
# ---------------------------------------------------------------------------
@bp.route('/cars/filter/body-type', methods=['GET'])
def filter_by_body_type():
    """GET /api/v1/cars/filter/body-type?bodyType="""
    limit, offset = _parse_pagination(request.args)
    body_type = request.args.get('bodyType')

    if not body_type:
        raise ValidationError("missing_bodyType", "Query parameter bodyType is required")

    repo = CarRepository()
    cars = repo.get_all()
    filtered = [c for c in cars if c.body_type and c.body_type.lower() == body_type.lower()]

    paginated = _paginate(filtered, limit, offset)
    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(filtered),
        'limit': limit,
        'offset': offset,
    }), 200


# ---------------------------------------------------------------------------
# Engine type filter
# ---------------------------------------------------------------------------
@bp.route('/cars/filter/engine-type', methods=['GET'])
def filter_by_engine_type():
    """GET /api/v1/cars/filter/engine-type?engineType="""
    limit, offset = _parse_pagination(request.args)
    engine_type = request.args.get('engineType')

    if not engine_type:
        raise ValidationError("missing_engineType", "Query parameter engineType is required")

    repo = CarRepository()
    cars = repo.get_all()
    filtered = [c for c in cars if c.engine_type and c.engine_type.lower() == engine_type.lower()]

    paginated = _paginate(filtered, limit, offset)
    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(filtered),
        'limit': limit,
        'offset': offset,
    }), 200


# ---------------------------------------------------------------------------
# Performance score filter (computed dynamically via Step 6)
# ---------------------------------------------------------------------------
@bp.route('/cars/filter/performance-score', methods=['GET'])
def filter_by_performance_score():
    """GET /api/v1/cars/filter/performance-score?minScore="""
    limit, offset = _parse_pagination(request.args)

    try:
        min_score = request.args.get('minScore')
        min_score = float(min_score) if min_score else 0.0
    except ValueError:
        raise ValidationError("invalid_minScore", "minScore must be a valid number")

    repo = CarRepository()
    cars = repo.get_all()

    engine = EvaluationEngine(safety_data_service=SafetyDataService())
    filtered = []
    for car in cars:
        try:
            result = engine.evaluate(car)
            if result.performance_score >= min_score:
                filtered.append(car)
        except Exception:
            # Skip cars that fail evaluation
            continue

    paginated = _paginate(filtered, limit, offset)
    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(filtered),
        'limit': limit,
        'offset': offset,
    }), 200


# ---------------------------------------------------------------------------
# Safety score filter (computed dynamically via Step 6)
# ---------------------------------------------------------------------------
@bp.route('/cars/filter/safety-score', methods=['GET'])
def filter_by_safety_score():
    """GET /api/v1/cars/filter/safety-score?minScore="""
    limit, offset = _parse_pagination(request.args)

    try:
        min_score = request.args.get('minScore')
        min_score = float(min_score) if min_score else 0.0
    except ValueError:
        raise ValidationError("invalid_minScore", "minScore must be a valid number")

    repo = CarRepository()
    cars = repo.get_all()

    engine = EvaluationEngine(safety_data_service=SafetyDataService())
    filtered = []
    for car in cars:
        try:
            result = engine.evaluate(car)
            if result.safety_score >= min_score:
                filtered.append(car)
        except Exception:
            continue

    paginated = _paginate(filtered, limit, offset)
    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(filtered),
        'limit': limit,
        'offset': offset,
    }), 200


# ---------------------------------------------------------------------------
# Total score filter (computed via Step 6 + Step 7 with default weights)
# ---------------------------------------------------------------------------
@bp.route('/cars/filter/total-score', methods=['GET'])
def filter_by_total_score():
    """GET /api/v1/cars/filter/total-score?minScore=

    Uses default weights only (0.5 / 0.5). No client weights allowed.
    """
    limit, offset = _parse_pagination(request.args)

    try:
        min_score = request.args.get('minScore')
        min_score = float(min_score) if min_score else 0.0
    except ValueError:
        raise ValidationError("invalid_minScore", "minScore must be a valid number")

    repo = CarRepository()
    cars = repo.get_all()

    engine = EvaluationEngine(safety_data_service=SafetyDataService())
    filtered = []
    for car in cars:
        try:
            result = engine.evaluate(car)
            agg = aggregate_scores(
                performance_score=result.performance_score,
                safety_score=result.safety_score,
                performance_weight=None,  # default 0.5
                safety_weight=None,        # default 0.5
            )
            if agg.total_score >= min_score:
                filtered.append(car)
        except Exception:
            continue

    paginated = _paginate(filtered, limit, offset)
    return jsonify({
        'cars': [_car_summary(c) for c in paginated],
        'total': len(filtered),
        'limit': limit,
        'offset': offset,
    }), 200


__all__ = ['bp']
