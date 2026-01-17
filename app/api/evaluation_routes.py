"""Evaluation endpoint (computed, read-only).

Exposes Step 6 Evaluation Engine for a single car.
"""
from flask import Blueprint, jsonify

from ..errors import NotFoundError, InternalServerError
from ..repositories import CarRepository
from ..evaluation import EvaluationEngine
from ..services.safety_data_service import SafetyDataService

bp = Blueprint('evaluation', __name__)


@bp.route('/cars/<int:car_id>/evaluation', methods=['GET'])
def evaluate_car(car_id: int):
    """GET /api/v1/cars/{id}/evaluation — Evaluate a single car.

    Returns:
        {
            "performanceScore": number,
            "safetyScore": number,
            "warnings": [...]
        }
    """
    repo = CarRepository()
    car = repo.get_by_id(car_id)

    if not car:
        raise NotFoundError("car_not_found", "Car not found")

    try:
        engine = EvaluationEngine(safety_data_service=SafetyDataService())
        result = engine.evaluate(car)
        return jsonify(result.to_dict()), 200
    except Exception:
        raise InternalServerError("evaluation_failed", "Failed to evaluate car")


__all__ = ['bp']
