"""Normalization utilities.

Pure mathematical helpers for min–max normalization, independent of cars or KPIs.
"""

from __future__ import annotations

from typing import List, Tuple

# Type alias for function returns: (score, warnings)
NormResult = Tuple[float, List[str]]


def normalize_higher_is_better(value: float, min_val: float, max_val: float) -> NormResult:
    """Min–max normalization where higher raw values yield higher scores.

    score = 100 * (value − min) / (max − min)

    Returns:
        (score, warnings) tuple
    """
    warnings: List[str] = []

    if max_val == min_val:
        warnings.append("Insufficient variance for normalization")
        return 50.0, warnings

    score = 100.0 * (value - min_val) / (max_val - min_val)
    return score, warnings


def normalize_lower_is_better(value: float, min_val: float, max_val: float) -> NormResult:
    """Inverted min–max normalization where lower raw values yield higher scores.

    score = 100 * (max − value) / (max − min)

    Returns:
        (score, warnings) tuple
    """
    warnings: List[str] = []

    if max_val == min_val:
        warnings.append("Insufficient variance for normalization")
        return 50.0, warnings

    score = 100.0 * (max_val - value) / (max_val - min_val)
    return score, warnings


__all__ = [
    'normalize_higher_is_better',
    'normalize_lower_is_better',
    'NormResult',
]
