"""Safety evaluator.

Computes a SafetyScore for ONE car using rating transformation (not min–max).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..models import Car, SafetyData


@dataclass
class SafetyEvaluationResult:
    """Result of a safety evaluation."""
    score: float
    warnings: List[str] = field(default_factory=list)


class SafetyEvaluator:
    """Evaluates safety ratings for a single car.

    Uses direct rating transformation (not cohort normalization):
        ratingScore = 25 * (r − 1)  for r ∈ [1, 5]
    """

    # Fixed aggregation weights
    WEIGHT_OVERALL = 0.50
    WEIGHT_FRONTAL = 0.20
    WEIGHT_SIDE = 0.20
    WEIGHT_ROLLOVER = 0.10

    # Rating attribute mapping: key -> (model attribute, weight)
    RATING_CONFIG = {
        'overall': ('overall_rating', 0.50),
        'frontal': ('frontal_rating', 0.20),
        'side': ('side_rating', 0.20),
        'rollover': ('rollover_rating', 0.10),
    }

    def __init__(self, safety_data_service=None):
        """Initialize evaluator.

        Args:
            safety_data_service: Optional SafetyDataService instance for fetching
                                 safety data. If None, uses car.safety_data directly.
        """
        self.safety_data_service = safety_data_service

    def evaluate(self, car: "Car") -> SafetyEvaluationResult:
        """Compute SafetyScore for a single car.

        Data source priority:
            1. SafetyDataService.get_for_car() if service provided
            2. car.safety_data relationship

        Returns:
            SafetyEvaluationResult with score and any warnings.
        """
        warnings: List[str] = []
        safety_data = self._get_safety_data(car, warnings)

        if safety_data is None:
            warnings.append("No safety data available")
            return SafetyEvaluationResult(score=0.0, warnings=warnings)

        sub_scores: Dict[str, float] = {}
        sub_weights: Dict[str, float] = {}
        missing_ratings: List[str] = []

        for name, (attr, weight) in self.RATING_CONFIG.items():
            rating = getattr(safety_data, attr, None)
            if rating is not None and self._is_valid_rating(rating):
                sub_scores[name] = self._transform_rating(rating)
                sub_weights[name] = weight
            else:
                missing_ratings.append(name)

        if missing_ratings:
            warnings.append(f"Incomplete safety data: missing {', '.join(missing_ratings)}")

        final_score = self._weighted_average(sub_scores, sub_weights, warnings)
        return SafetyEvaluationResult(score=final_score, warnings=warnings)

    def _get_safety_data(self, car: "Car", warnings: List[str]) -> Optional["SafetyData"]:
        """Retrieve safety data for car, preferring service if available."""
        if self.safety_data_service is not None:
            try:
                return self.safety_data_service.get_for_car(car)
            except Exception as e:
                warnings.append(f"Failed to fetch safety data: {str(e)}")
                # Fall back to cached relationship
                return car.safety_data
        return car.safety_data

    def _is_valid_rating(self, rating: int) -> bool:
        """Check if rating is in valid range [1, 5]."""
        return isinstance(rating, (int, float)) and 1 <= rating <= 5

    def _transform_rating(self, rating: int) -> float:
        """Transform a 1-5 rating to 0-100 score.

        Formula: ratingScore = 25 * (r − 1)
            r=1 → 0
            r=2 → 25
            r=3 → 50
            r=4 → 75
            r=5 → 100
        """
        return 25.0 * (rating - 1)

    def _weighted_average(
        self,
        scores: Dict[str, float],
        weights: Dict[str, float],
        warnings: List[str],
    ) -> float:
        """Compute weighted average, renormalizing weights if some scores missing."""
        if not scores:
            warnings.append("No safety ratings available for scoring")
            return 0.0

        total_weight = sum(weights.values())
        if total_weight == 0:
            return 0.0

        # Renormalize: divide by actual total weight to get proper average
        weighted_sum = sum(scores[k] * weights[k] for k in scores)
        return weighted_sum / total_weight


__all__ = ['SafetyEvaluator', 'SafetyEvaluationResult']
