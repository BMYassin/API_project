"""Evaluation module.

Exports the evaluation engine and supporting components.
"""

from .cohort_selector import CohortSelector
from .normalization import normalize_higher_is_better, normalize_lower_is_better
from .performance_evaluator import PerformanceEvaluator, PerformanceEvaluationResult
from .safety_evaluator import SafetyEvaluator, SafetyEvaluationResult
from .evaluation_engine import EvaluationEngine, EvaluationResult

__all__ = [
    'CohortSelector',
    'normalize_higher_is_better',
    'normalize_lower_is_better',
    'PerformanceEvaluator',
    'PerformanceEvaluationResult',
    'SafetyEvaluator',
    'SafetyEvaluationResult',
    'EvaluationEngine',
    'EvaluationResult',
]
