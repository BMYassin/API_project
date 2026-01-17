"""Comparison endpoint (computed, read-only).

Exposes Step 7 Comparison Engine for two cars.
"""
from typing import List, Optional

from flask import Blueprint, jsonify, request

from ..errors import ValidationError, NotFoundError, InternalServerError
from ..repositories import CarRepository
from ..evaluation import EvaluationEngine
from ..comparision.comparison_engine import ComparisonEngine
from ..comparision.score_aggregator import InvalidWeightError
from ..services.safety_data_service import SafetyDataService

bp = Blueprint('comparison', __name__)


def _get_car_id_param(name_variants: List[str]) -> Optional[str]:
    """Get a car ID parameter from request args, checking multiple naming variants.
    
    Args:
        name_variants: List of parameter names to check (in priority order)
    
    Returns:
        The parameter value as string, or None if not found/empty
    """
    for name in name_variants:
        value = request.args.get(name)
        if value is not None and value.strip() != '':
            return value.strip()
    return None


def _car_summary(car) -> dict:
    """Convert a Car to a summary dict for API response."""
    return {
        'id': car.id,
        'brand': car.brand,
        'model': car.model,
        'year': car.year,
    }


@bp.route('/cars/compare', methods=['GET'])
def compare_cars():
    """GET /api/v1/cars/compare — Compare two cars.

    Query params:
        carA / car1_id / car_a (required) — id of first car
        carB / car2_id / car_b (required) — id of second car
        performanceWeight (optional) — weight for performance score (0-1)
        safetyWeight (optional) — weight for safety score (0-1)

    Returns:
        {
            "carA": {"id": ..., "brand": "...", "model": "...", "year": ...},
            "carB": {"id": ..., "brand": "...", "model": "...", "year": ...},
            "car1": {..., "totalScore": ..., "performanceScore": ..., "safetyScore": ...},
            "car2": {..., "totalScore": ..., "performanceScore": ..., "safetyScore": ...},
            "totalScoreA": number,
            "totalScoreB": number,
            "winner": "A" | "B" | "TIE" | "car1" | "car2" | "draw",
            "delta": number,
            "comparabilityScore": number,
            "comparabilityLevel": "HIGH" | "MEDIUM" | "LOW",
            "weights": {"performance": number, "safety": number},
            "warnings": [...]
        }
    """
    # Parse required params - accept multiple naming conventions
    car_a_str = _get_car_id_param(['carA', 'car1_id', 'car_a'])
    car_b_str = _get_car_id_param(['carB', 'car2_id', 'car_b'])

    if not car_a_str or not car_b_str:
        raise ValidationError("missing_carA_or_carB", "Both carA and carB query parameters are required")

    # Validate car IDs are integers
    try:
        car_a_id = int(car_a_str)
    except ValueError:
        raise ValidationError("invalid_car_id", f"Car ID must be an integer, got: {car_a_str}")

    try:
        car_b_id = int(car_b_str)
    except ValueError:
        raise ValidationError("invalid_car_id", f"Car ID must be an integer, got: {car_b_str}")

    # Parse optional weights
    perf_weight_str = request.args.get('performanceWeight')
    safety_weight_str = request.args.get('safetyWeight')

    perf_weight = None
    safety_weight = None

    try:
        if perf_weight_str is not None and perf_weight_str.strip() != '':
            perf_weight = float(perf_weight_str)
        if safety_weight_str is not None and safety_weight_str.strip() != '':
            safety_weight = float(safety_weight_str)
    except ValueError:
        raise ValidationError("invalid_weights", "Weight parameters must be valid numbers")

    # Look up cars
    repo = CarRepository()
    car_a = repo.get_by_id(car_a_id)
    car_b = repo.get_by_id(car_b_id)

    if not car_a or not car_b:
        missing = []
        if not car_a:
            missing.append(f"carA (id={car_a_id})")
        if not car_b:
            missing.append(f"carB (id={car_b_id})")
        raise NotFoundError("car_not_found", f"Car not found: {', '.join(missing)}")

    # Run comparison using Step 7 ComparisonEngine
    try:
        eval_engine = EvaluationEngine(safety_data_service=SafetyDataService())
        comparison_engine = ComparisonEngine(evaluation_engine=eval_engine)
        result = comparison_engine.compare(
            car_a=car_a,
            car_b=car_b,
            performance_weight=perf_weight,
            safety_weight=safety_weight,
        )

        # Get evaluation results for individual scores
        eval_a = eval_engine.evaluate(car_a)
        eval_b = eval_engine.evaluate(car_b)

        # Determine effective weights used
        effective_perf_weight = perf_weight if perf_weight is not None else 0.5
        effective_safety_weight = safety_weight if safety_weight is not None else 0.5

        # Build response with both API formats for compatibility
        # Original format (totalScoreA, totalScoreB, winner as A/B/TIE)
        response = result.to_dict()

        # Add car summaries (required by spec)
        response['carA'] = _car_summary(car_a)
        response['carB'] = _car_summary(car_b)

        # Add UI-friendly format (car1, car2, winner as car1/car2/draw)
        response['car1'] = {
            **_car_summary(car_a),
            'totalScore': result.total_score_a,
            'performanceScore': eval_a.performance_score,
            'safetyScore': eval_a.safety_score,
        }
        response['car2'] = {
            **_car_summary(car_b),
            'totalScore': result.total_score_b,
            'performanceScore': eval_b.performance_score,
            'safetyScore': eval_b.safety_score,
        }

        # Map winner for UI compatibility
        winner_map = {'A': 'car1', 'B': 'car2', 'TIE': 'draw'}
        response['winner'] = winner_map.get(result.winner.value, result.winner.value)

        # Add weights info for UI display
        response['weights'] = {
            'performance': effective_perf_weight,
            'safety': effective_safety_weight,
        }

        return jsonify(response), 200

    except InvalidWeightError as e:
        raise ValidationError("invalid_weights", str(e) if str(e) else "Weight values must be between 0 and 1 and sum to 1")
    except Exception:
        raise InternalServerError("comparison_failed", "Failed to compare cars")


__all__ = ['bp']
