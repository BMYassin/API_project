"""Performance evaluator.

Computes a PerformanceScore for ONE car using cohort-based min–max normalization.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, TYPE_CHECKING

from .cohort_selector import CohortSelector
from .normalization import normalize_higher_is_better, normalize_lower_is_better

if TYPE_CHECKING:
    from ..models import Car, PerformanceData


@dataclass
class PerformanceEvaluationResult:
    """Result of a performance evaluation."""
    score: float
    warnings: List[str] = field(default_factory=list)


class PerformanceEvaluator:
    """Evaluates performance KPIs for a single car against its cohort."""

    # Fixed aggregation weights
    WEIGHT_ACCELERATION = 0.45
    WEIGHT_TOP_SPEED = 0.35
    WEIGHT_EFFICIENCY = 0.20

    def __init__(self, cohort_selector: Optional[CohortSelector] = None):
        self.cohort_selector = cohort_selector or CohortSelector()

    def evaluate(self, car: "Car") -> PerformanceEvaluationResult:
        """Compute PerformanceScore for a single car.

        Returns:
            PerformanceEvaluationResult with score and any warnings.
        """
        warnings: List[str] = []
        perf = car.performance_data

        # Handle missing performance data entirely
        if perf is None:
            warnings.append("No performance data available")
            return PerformanceEvaluationResult(score=0.0, warnings=warnings)

        # Gather cohort for normalization
        cohort = self.cohort_selector.select_cohort(car)
        cohort_perf = self._extract_cohort_performance(cohort)

        # Include target car's own data in min/max calculations
        cohort_perf.append(perf)

        # Extract raw values
        accel_val = perf.acceleration
        top_speed_val = perf.top_speed
        fuel_val = perf.fuel_consumption

        sub_scores: Dict[str, float] = {}
        sub_weights: Dict[str, float] = {}

        # Acceleration (lower is better)
        if accel_val is not None:
            min_a, max_a = self._get_range(cohort_perf, 'acceleration')
            if min_a is not None and max_a is not None:
                score, w = normalize_lower_is_better(accel_val, min_a, max_a)
                warnings.extend(w)
                sub_scores['acceleration'] = score
                sub_weights['acceleration'] = self.WEIGHT_ACCELERATION
            else:
                warnings.append("Insufficient cohort data for acceleration normalization")
        else:
            warnings.append("Missing acceleration data")

        # Top speed (higher is better)
        if top_speed_val is not None:
            min_ts, max_ts = self._get_range(cohort_perf, 'top_speed')
            if min_ts is not None and max_ts is not None:
                score, w = normalize_higher_is_better(top_speed_val, min_ts, max_ts)
                warnings.extend(w)
                sub_scores['top_speed'] = score
                sub_weights['top_speed'] = self.WEIGHT_TOP_SPEED
            else:
                warnings.append("Insufficient cohort data for top speed normalization")
        else:
            warnings.append("Missing top speed data")

        # Fuel consumption/economy (lower is better — assuming L/100km or similar)
        # Note: if fuel_consumption represents MPG (higher is better), invert this logic
        if fuel_val is not None:
            min_f, max_f = self._get_range(cohort_perf, 'fuel_consumption')
            if min_f is not None and max_f is not None:
                score, w = normalize_lower_is_better(fuel_val, min_f, max_f)
                warnings.extend(w)
                sub_scores['efficiency'] = score
                sub_weights['efficiency'] = self.WEIGHT_EFFICIENCY
            else:
                warnings.append("Insufficient cohort data for fuel efficiency normalization")
        else:
            warnings.append("Missing fuel consumption data")

        # Compute weighted average with renormalization if some KPIs missing
        final_score = self._weighted_average(sub_scores, sub_weights, warnings)

        return PerformanceEvaluationResult(score=final_score, warnings=warnings)

    def _extract_cohort_performance(self, cohort: List["Car"]) -> List["PerformanceData"]:
        """Extract non-null PerformanceData from cohort cars."""
        return [c.performance_data for c in cohort if c.performance_data is not None]

    def _get_range(
        self, perf_list: List["PerformanceData"], attr: str
    ) -> tuple[Optional[float], Optional[float]]:
        """Get min and max for an attribute across performance data list."""
        values = [getattr(p, attr) for p in perf_list if getattr(p, attr, None) is not None]
        if not values:
            return None, None
        return min(values), max(values)

    def _weighted_average(
        self,
        scores: Dict[str, float],
        weights: Dict[str, float],
        warnings: List[str],
    ) -> float:
        """Compute weighted average, renormalizing weights if some scores missing."""
        if not scores:
            warnings.append("No performance KPIs available for scoring")
            return 0.0

        total_weight = sum(weights.values())
        if total_weight == 0:
            return 0.0

        weighted_sum = sum(scores[k] * weights[k] for k in scores)
        return weighted_sum / total_weight 

    def _all_weights(self) -> List[float]:
        return [self.WEIGHT_ACCELERATION, self.WEIGHT_TOP_SPEED, self.WEIGHT_EFFICIENCY]


__all__ = ['PerformanceEvaluator', 'PerformanceEvaluationResult']
