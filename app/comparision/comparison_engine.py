"""Comparison engine module.

Single public entry point for vehicle comparison.
Orchestrates comparability assessment, score aggregation, and winner determination.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from .comparability import assess_comparability, ComparabilityLevel
from .score_aggregator import aggregate_scores, InvalidWeightError
from .winner_determination import determine_winner, Winner

if TYPE_CHECKING:
    from ..models import Car
    from ..evaluation import EvaluationEngine


@dataclass
class ComparisonResult:
    """Structured comparison result for two vehicles."""
    total_score_a: float
    total_score_b: float
    winner: Winner
    delta: float
    comparability_score: float
    comparability_level: ComparabilityLevel
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format matching the specification."""
        return {
            "totalScoreA": self.total_score_a,
            "totalScoreB": self.total_score_b,
            "winner": self.winner.value,
            "delta": self.delta,
            "comparabilityScore": self.comparability_score,
            "comparabilityLevel": self.comparability_level.value,
            "warnings": self.warnings,
        }


class ComparisonEngine:
    """Orchestrates vehicle comparison.
    
    Responsibilities:
        - Accept two car entities and optional weights
        - Call Step 6 evaluation engine for both cars
        - Compute comparability score and level
        - Compute total scores (weighted)
        - Determine winner and delta
        - Merge warnings from all sources
        - Return structured comparison result
    
    Does NOT:
        - Re-implement evaluation logic
        - Handle HTTP concerns
        - Persist anything
        - Access external APIs
    """

    def __init__(self, evaluation_engine: "EvaluationEngine"):
        """Initialize the comparison engine.
        
        Args:
            evaluation_engine: The evaluation engine instance (from Step 6)
        """
        self.evaluation_engine = evaluation_engine

    def compare(
        self,
        car_a: "Car",
        car_b: "Car",
        performance_weight: Optional[float] = None,
        safety_weight: Optional[float] = None,
    ) -> ComparisonResult:
        """Compare two vehicles and return structured comparison result.
        
        Args:
            car_a: First car to compare
            car_b: Second car to compare
            performance_weight: Optional weight for performance score (0-1)
            safety_weight: Optional weight for safety score (0-1)
        
        Returns:
            ComparisonResult with all comparison data
        
        Raises:
            InvalidWeightError: If weight configuration is invalid
        """
        all_warnings: List[str] = []

        # Step 1: Evaluate both cars using Step 6 evaluation engine
        eval_result_a = self.evaluation_engine.evaluate(car_a)
        eval_result_b = self.evaluation_engine.evaluate(car_b)

        # Collect evaluation warnings
        all_warnings.extend(eval_result_a.warnings)
        all_warnings.extend(eval_result_b.warnings)

        # Step 2: Assess comparability between the two vehicles
        comparability_result = assess_comparability(car_a, car_b)
        all_warnings.extend(comparability_result.warnings)

        # Step 3: Aggregate scores for both cars
        aggregated_a = aggregate_scores(
            performance_score=eval_result_a.performance_score,
            safety_score=eval_result_a.safety_score,
            performance_weight=performance_weight,
            safety_weight=safety_weight,
        )
        aggregated_b = aggregate_scores(
            performance_score=eval_result_b.performance_score,
            safety_score=eval_result_b.safety_score,
            performance_weight=performance_weight,
            safety_weight=safety_weight,
        )

        # Step 4: Determine winner
        winner_result = determine_winner(
            total_score_a=aggregated_a.total_score,
            total_score_b=aggregated_b.total_score,
        )

        # Step 5: Build and return structured result
        return ComparisonResult(
            total_score_a=aggregated_a.total_score,
            total_score_b=aggregated_b.total_score,
            winner=winner_result.winner,
            delta=winner_result.delta,
            comparability_score=comparability_result.score,
            comparability_level=comparability_result.level,
            warnings=all_warnings,
        )


__all__ = [
    "ComparisonResult",
    "ComparisonEngine",
]