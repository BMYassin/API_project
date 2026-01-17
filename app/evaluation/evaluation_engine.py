"""Evaluation engine.

Orchestrates single-car evaluation by coordinating cohort selection,
performance evaluation, and safety evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from .cohort_selector import CohortSelector
from .performance_evaluator import PerformanceEvaluator
from .safety_evaluator import SafetyEvaluator

if TYPE_CHECKING:
    from ..models import Car
    from ..services.safety_data_service import SafetyDataService


@dataclass
class EvaluationResult:
    """Final evaluation result for a single car."""
    performance_score: float
    safety_score: float
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            'performanceScore': self.performance_score,
            'safetyScore': self.safety_score,
            'warnings': self.warnings,
        }


class EvaluationEngine:
    """Coordinates single-car evaluation.

    Responsibilities:
        - Accept a Car entity
        - Select cohort via CohortSelector
        - Compute PerformanceScore via PerformanceEvaluator
        - Compute SafetyScore via SafetyEvaluator
        - Collect and merge warnings
        - Return final EvaluationResult

    Does NOT:
        - Compute total/aggregate score
        - Apply client-provided weights
        - Handle HTTP concerns
        - Persist anything
    """

    def __init__(
        self,
        cohort_selector: Optional[CohortSelector] = None,
        performance_evaluator: Optional[PerformanceEvaluator] = None,
        safety_evaluator: Optional[SafetyEvaluator] = None,
        safety_data_service: Optional["SafetyDataService"] = None,
    ):
        """Initialize the evaluation engine.

        Args:
            cohort_selector: CohortSelector instance (creates default if None)
            performance_evaluator: PerformanceEvaluator instance (creates default if None)
            safety_evaluator: SafetyEvaluator instance (creates default if None)
            safety_data_service: SafetyDataService for fetching safety data
        """
        self.cohort_selector = cohort_selector or CohortSelector()
        self.performance_evaluator = performance_evaluator or PerformanceEvaluator(
            cohort_selector=self.cohort_selector
        )
        self.safety_evaluator = safety_evaluator or SafetyEvaluator(
            safety_data_service=safety_data_service
        )

    def evaluate(self, car: "Car") -> EvaluationResult:
        """Evaluate a single car and return scores with warnings.

        Args:
            car: The Car entity to evaluate

        Returns:
            EvaluationResult containing performanceScore, safetyScore, and warnings
        """
        all_warnings: List[str] = []

        # Compute performance score
        perf_result = self.performance_evaluator.evaluate(car)
        all_warnings.extend(perf_result.warnings)

        # Compute safety score
        safety_result = self.safety_evaluator.evaluate(car)
        all_warnings.extend(safety_result.warnings)

        return EvaluationResult(
            performance_score=round(perf_result.score, 2),
            safety_score=round(safety_result.score, 2),
            warnings=all_warnings,
        )


__all__ = ['EvaluationEngine', 'EvaluationResult']
