"""Admin analytics service.

Computes derived analytical overview of the vehicle dataset.
Read-only operations only — no persistence or tracking.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ..repositories import CarRepository
from ..evaluation import EvaluationEngine
from ..services.safety_data_service import SafetyDataService


# Default weights for total score calculation
DEFAULT_PERFORMANCE_WEIGHT = 0.5
DEFAULT_SAFETY_WEIGHT = 0.5

# Number of vehicles to include in top/bottom extremes
DEFAULT_EXTREMES_COUNT = 5


@dataclass
class CarScore:
    """Intermediate structure holding a car and its computed scores."""
    car_id: int
    brand: str
    model: str
    year: int
    performance_score: float
    safety_score: float
    total_score: float


@dataclass
class ScoreStats:
    """Statistics for a score category."""
    min_val: int
    max_val: int
    avg_val: int

    def to_dict(self) -> Dict[str, int]:
        return {
            'min': self.min_val,
            'max': self.max_val,
            'avg': self.avg_val,
        }


class AdminAnalyticsService:
    """Service for computing admin analytics.

    Responsibilities:
        - Retrieve all cars via repository
        - Evaluate each car independently using default weights
        - Aggregate results to compute dataset overview, score statistics,
          score distributions, and extremes

    Does NOT:
        - Persist anything
        - Track user behavior
        - Apply cohort-based normalization for analytics
    """

    def __init__(
        self,
        car_repository: Optional[CarRepository] = None,
        performance_weight: float = DEFAULT_PERFORMANCE_WEIGHT,
        safety_weight: float = DEFAULT_SAFETY_WEIGHT,
        extremes_count: int = DEFAULT_EXTREMES_COUNT,
    ):
        self.car_repo = car_repository or CarRepository()
        self.performance_weight = performance_weight
        self.safety_weight = safety_weight
        self.extremes_count = extremes_count

    def get_overview(self) -> Dict[str, Any]:
        """Compute and return the full admin analytics overview.

        Returns:
            Dictionary containing:
                - datasetOverview: vehicle counts by body type and engine type
                - scoreStatistics: min/max/avg for performance, safety, total
                - scoreDistributions: bucketed counts for performance score
                - extremes: top and bottom cars by total score
        """
        cars = self.car_repo.get_all()

        if not cars:
            return self._empty_overview()

        # Evaluate all cars and collect scores
        car_scores = self._evaluate_all_cars(cars)

        # Build response
        return {
            'datasetOverview': self._compute_dataset_overview(cars),
            'scoreStatistics': self._compute_score_statistics(car_scores),
            'scoreDistributions': self._compute_score_distributions(car_scores),
            'extremes': self._compute_extremes(car_scores),
        }

    def _evaluate_all_cars(self, cars) -> List[CarScore]:
        """Evaluate each car and return list of CarScore objects."""
        engine = EvaluationEngine(safety_data_service=SafetyDataService())
        car_scores: List[CarScore] = []

        for car in cars:
            try:
                result = engine.evaluate(car)
                perf = result.performance_score
                safety = result.safety_score
                total = (perf * self.performance_weight) + (safety * self.safety_weight)

                car_scores.append(CarScore(
                    car_id=car.id,
                    brand=car.brand,
                    model=car.model,
                    year=car.year,
                    performance_score=perf,
                    safety_score=safety,
                    total_score=round(total, 2),
                ))
            except Exception:
                # Skip cars that fail evaluation (e.g., missing data)
                continue

        return car_scores

    def _compute_dataset_overview(self, cars) -> Dict[str, Any]:
        """Compute dataset overview statistics."""
        by_body_type: Dict[str, int] = {}
        by_engine_type: Dict[str, int] = {}

        for car in cars:
            # Count by body type
            bt = car.body_type or 'unknown'
            by_body_type[bt] = by_body_type.get(bt, 0) + 1

            # Count by engine type
            et = car.engine_type or 'unknown'
            by_engine_type[et] = by_engine_type.get(et, 0) + 1

        return {
            'totalVehicles': len(cars),
            'byBodyType': by_body_type,
            'byEngineType': by_engine_type,
        }

    def _compute_score_statistics(self, car_scores: List[CarScore]) -> Dict[str, Any]:
        """Compute min/max/avg for each score category."""
        if not car_scores:
            return self._empty_score_statistics()

        perf_scores = [cs.performance_score for cs in car_scores]
        safety_scores = [cs.safety_score for cs in car_scores]
        total_scores = [cs.total_score for cs in car_scores]

        return {
            'performance': self._calc_stats(perf_scores).to_dict(),
            'safety': self._calc_stats(safety_scores).to_dict(),
            'total': self._calc_stats(total_scores).to_dict(),
        }

    def _calc_stats(self, scores: List[float]) -> ScoreStats:
        """Calculate min, max, avg for a list of scores."""
        if not scores:
            return ScoreStats(min_val=0, max_val=0, avg_val=0)

        return ScoreStats(
            min_val=int(round(min(scores))),
            max_val=int(round(max(scores))),
            avg_val=int(round(sum(scores) / len(scores))),
        )

    def _compute_score_distributions(self, car_scores: List[CarScore]) -> Dict[str, Any]:
        """Compute bucketed counts for performance scores."""
        buckets = {
            '0-20': 0,
            '21-40': 0,
            '41-60': 0,
            '61-80': 0,
            '81-100': 0,
        }

        for cs in car_scores:
            score = cs.performance_score
            if score <= 20:
                buckets['0-20'] += 1
            elif score <= 40:
                buckets['21-40'] += 1
            elif score <= 60:
                buckets['41-60'] += 1
            elif score <= 80:
                buckets['61-80'] += 1
            else:
                buckets['81-100'] += 1

        return {
            'performance': buckets,
        }

    def _compute_extremes(self, car_scores: List[CarScore]) -> Dict[str, Any]:
        """Compute top N and bottom N cars by total score."""
        if not car_scores:
            return {'topCars': [], 'bottomCars': []}

        # Sort by total score descending
        sorted_scores = sorted(car_scores, key=lambda cs: cs.total_score, reverse=True)

        top_cars = [
            self._car_summary(cs)
            for cs in sorted_scores[:self.extremes_count]
        ]

        bottom_cars = [
            self._car_summary(cs)
            for cs in sorted_scores[-self.extremes_count:][::-1]  # Reverse to show worst first
        ]

        return {
            'topCars': top_cars,
            'bottomCars': bottom_cars,
        }

    def _car_summary(self, car_score: CarScore) -> Dict[str, Any]:
        """Create a car summary dict from a CarScore."""
        return {
            'id': car_score.car_id,
            'brand': car_score.brand,
            'model': car_score.model,
            'year': car_score.year,
        }

    def _empty_overview(self) -> Dict[str, Any]:
        """Return empty overview when no cars exist."""
        return {
            'datasetOverview': {
                'totalVehicles': 0,
                'byBodyType': {},
                'byEngineType': {},
            },
            'scoreStatistics': self._empty_score_statistics(),
            'scoreDistributions': {
                'performance': {
                    '0-20': 0,
                    '21-40': 0,
                    '41-60': 0,
                    '61-80': 0,
                    '81-100': 0,
                },
            },
            'extremes': {
                'topCars': [],
                'bottomCars': [],
            },
        }

    def _empty_score_statistics(self) -> Dict[str, Any]:
        """Return empty score statistics."""
        empty_stats = {'min': 0, 'max': 0, 'avg': 0}
        return {
            'performance': empty_stats.copy(),
            'safety': empty_stats.copy(),
            'total': empty_stats.copy(),
        }


__all__ = ['AdminAnalyticsService']
