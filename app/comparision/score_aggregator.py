"""Score aggregation module.

Combines PerformanceScore and SafetyScore into a TotalScore
using configurable weights.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


class InvalidWeightError(ValueError):
    """Raised when weight configuration is invalid."""
    pass


# Default weights
DEFAULT_PERFORMANCE_WEIGHT = 0.5
DEFAULT_SAFETY_WEIGHT = 0.5

# Tolerance for weight sum validation
WEIGHT_SUM_TOLERANCE = 0.01


@dataclass
class AggregatedScore:
    """Result of score aggregation."""
    total_score: float
    performance_weight: float
    safety_weight: float

    def to_dict(self) -> dict:
        """Convert to dictionary format."""
        return {
            "totalScore": self.total_score,
            "performanceWeight": self.performance_weight,
            "safetyWeight": self.safety_weight,
        }


def _validate_single_weight(weight: float, name: str) -> None:
    """Validate that a single weight is within [0, 1].
    
    Args:
        weight: The weight value to validate
        name: Name of the weight for error messages
    
    Raises:
        InvalidWeightError: If weight is not in [0, 1]
    """
    if not (0 <= weight <= 1):
        raise InvalidWeightError(
            f"Weight '{name}' must be between 0 and 1, got {weight}"
        )


def _resolve_weights(
    w_p: Optional[float] = None,
    w_s: Optional[float] = None,
) -> tuple[float, float]:
    """Resolve and validate weight configuration.
    
    Rules:
        - If neither provided: use defaults (0.5, 0.5)
        - If only w_p provided: w_s = 1 - w_p
        - If only w_s provided: w_p = 1 - w_s
        - If both provided: verify |w_p + w_s - 1| <= 0.01
    
    Args:
        w_p: Optional performance weight
        w_s: Optional safety weight
    
    Returns:
        Tuple of (performance_weight, safety_weight)
    
    Raises:
        InvalidWeightError: If weights are invalid
    """
    # Case: Neither provided - use defaults
    if w_p is None and w_s is None:
        return DEFAULT_PERFORMANCE_WEIGHT, DEFAULT_SAFETY_WEIGHT
    
    # Case: Only performance weight provided
    if w_p is not None and w_s is None:
        _validate_single_weight(w_p, "performance_weight")
        return w_p, 1.0 - w_p
    
    # Case: Only safety weight provided
    if w_p is None and w_s is not None:
        _validate_single_weight(w_s, "safety_weight")
        return 1.0 - w_s, w_s
    
    # Case: Both provided - validate sum
    _validate_single_weight(w_p, "performance_weight")
    _validate_single_weight(w_s, "safety_weight")
    
    weight_sum = w_p + w_s
    if abs(weight_sum - 1.0) > WEIGHT_SUM_TOLERANCE:
        raise InvalidWeightError(
            f"Weights must sum to 1 (tolerance: {WEIGHT_SUM_TOLERANCE}), "
            f"got performance_weight={w_p} + safety_weight={w_s} = {weight_sum}"
        )
    
    return w_p, w_s


def aggregate_scores(
    performance_score: float,
    safety_score: float,
    performance_weight: Optional[float] = None,
    safety_weight: Optional[float] = None,
) -> AggregatedScore:
    """Combine PerformanceScore and SafetyScore into a TotalScore.
    
    Formula:
        TotalScore = w_p * PerformanceScore + w_s * SafetyScore
    
    Args:
        performance_score: The performance score from evaluation (0-100)
        safety_score: The safety score from evaluation (0-100)
        performance_weight: Optional weight for performance (0-1)
        safety_weight: Optional weight for safety (0-1)
    
    Returns:
        AggregatedScore containing total score and weights used
    
    Raises:
        InvalidWeightError: If weight configuration is invalid
    """
    # Resolve and validate weights
    w_p, w_s = _resolve_weights(performance_weight, safety_weight)
    
    # Compute weighted total score
    total_score = w_p * performance_score + w_s * safety_score
    total_score = round(total_score, 2)
    
    return AggregatedScore(
        total_score=total_score,
        performance_weight=w_p,
        safety_weight=w_s,
    )


__all__ = [
    "InvalidWeightError",
    "AggregatedScore",
    "aggregate_scores",
]