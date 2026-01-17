"""Comparability assessment module.

Assesses how meaningful a comparison is between two vehicles based on
persistent attributes: bodyType, engineType, and year.

Comparison is never rejected - comparability is reported, not enforced.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from ..models import Car


class ComparabilityLevel(Enum):
    """Comparability level classification."""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


# Internal combustion engine types for similarity calculation
INTERNAL_COMBUSTION_ENGINES = frozenset({
    "gasoline",
    "diesel",
    "petrol",
    "gas",
    "lpg",
    "cng",
    "flex",
    "biofuel",
})


@dataclass
class ComparabilityResult:
    """Result of comparability assessment between two vehicles."""
    score: float
    level: ComparabilityLevel
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary format."""
        return {
            "comparabilityScore": self.score,
            "comparabilityLevel": self.level.value,
            "warnings": self.warnings,
        }


def _compute_body_type_similarity(body_type_a: str, body_type_b: str) -> float:
    """Compute body type similarity score.
    
    Args:
        body_type_a: Body type of car A (case-insensitive)
        body_type_b: Body type of car B (case-insensitive)
    
    Returns:
        1 if body types match, 0 otherwise
    """
    return 1.0 if body_type_a.lower().strip() == body_type_b.lower().strip() else 0.0


def _compute_year_score(year_a: int, year_b: int) -> float:
    """Compute year similarity score based on production year difference.
    
    Args:
        year_a: Production year of car A
        year_b: Production year of car B
    
    Returns:
        1 if yearDiff <= 2
        0.5 if 3 <= yearDiff <= 5
        0 if yearDiff > 5
    """
    year_diff = abs(year_a - year_b)
    
    if year_diff <= 2:
        return 1.0
    elif year_diff <= 5:
        return 0.5
    else:
        return 0.0


def _is_internal_combustion(engine_type: str) -> bool:
    """Check if an engine type is internal combustion.
    
    Args:
        engine_type: Engine type string
    
    Returns:
        True if the engine is an internal combustion type
    """
    return engine_type.lower().strip() in INTERNAL_COMBUSTION_ENGINES


def _compute_engine_type_similarity(engine_type_a: str, engine_type_b: str) -> float:
    """Compute engine type similarity score.
    
    Args:
        engine_type_a: Engine type of car A (case-insensitive)
        engine_type_b: Engine type of car B (case-insensitive)
    
    Returns:
        1 if engine types match exactly
        0.5 if both are internal combustion engines
        0 otherwise
    """
    engine_a_normalized = engine_type_a.lower().strip()
    engine_b_normalized = engine_type_b.lower().strip()
    
    if engine_a_normalized == engine_b_normalized:
        return 1.0
    elif _is_internal_combustion(engine_type_a) and _is_internal_combustion(engine_type_b):
        return 0.5
    else:
        return 0.0


def _determine_level(score: float) -> ComparabilityLevel:
    """Determine comparability level from score.
    
    Args:
        score: Comparability score (0 to 1)
    
    Returns:
        HIGH if score >= 0.8
        MEDIUM if 0.5 <= score < 0.8
        LOW if score < 0.5
    """
    if score >= 0.8:
        return ComparabilityLevel.HIGH
    elif score >= 0.5:
        return ComparabilityLevel.MEDIUM
    else:
        return ComparabilityLevel.LOW


def _generate_warnings(
    body_type_a: str,
    body_type_b: str,
    year_a: int,
    year_b: int,
    engine_type_a: str,
    engine_type_b: str,
    level: ComparabilityLevel,
) -> List[str]:
    """Generate warnings when comparability is LOW.
    
    Args:
        body_type_a: Body type of car A
        body_type_b: Body type of car B
        year_a: Production year of car A
        year_b: Production year of car B
        engine_type_a: Engine type of car A
        engine_type_b: Engine type of car B
        level: Computed comparability level
    
    Returns:
        List of warning strings explaining low comparability
    """
    if level != ComparabilityLevel.LOW:
        return []
    
    warnings = []
    
    # Check body type mismatch
    if body_type_a.lower().strip() != body_type_b.lower().strip():
        warnings.append(
            f"Body type mismatch: '{body_type_a}' vs '{body_type_b}'. "
            "Comparison may not be meaningful for vehicles of different body types."
        )
    
    # Check year gap
    year_diff = abs(year_a - year_b)
    if year_diff > 5:
        warnings.append(
            f"Large production year gap: {year_diff} years ({year_a} vs {year_b}). "
            "Vehicles from different eras may have incomparable technologies."
        )
    
    # Check engine type mismatch
    engine_a_normalized = engine_type_a.lower().strip()
    engine_b_normalized = engine_type_b.lower().strip()
    if engine_a_normalized != engine_b_normalized:
        is_ice_a = _is_internal_combustion(engine_type_a)
        is_ice_b = _is_internal_combustion(engine_type_b)
        if not (is_ice_a and is_ice_b):
            warnings.append(
                f"Engine type mismatch: '{engine_type_a}' vs '{engine_type_b}'. "
                "Different propulsion systems may have fundamentally different characteristics."
            )
    
    return warnings


def assess_comparability(car_a: "Car", car_b: "Car") -> ComparabilityResult:
    """Assess how meaningful a comparison is between two vehicles.
    
    Uses only persistent attributes: bodyType, engineType, and year.
    Comparison is never rejected - comparability is reported, not enforced.
    
    Formula:
        ComparabilityScore = 0.5 * sameBodyType + 0.3 * yearScore + 0.2 * sameEngineType
    
    Args:
        car_a: First car to compare
        car_b: Second car to compare
    
    Returns:
        ComparabilityResult with score, level, and any warnings
    """
    # Extract attributes
    body_type_a = car_a.body_type
    body_type_b = car_b.body_type
    year_a = car_a.year
    year_b = car_b.year
    engine_type_a = car_a.engine_type
    engine_type_b = car_b.engine_type
    
    # Compute individual indicators
    body_type_similarity = _compute_body_type_similarity(body_type_a, body_type_b)
    year_score = _compute_year_score(year_a, year_b)
    engine_type_similarity = _compute_engine_type_similarity(engine_type_a, engine_type_b)
    
    # Aggregate score with weights
    score = (
        0.5 * body_type_similarity +
        0.3 * year_score +
        0.2 * engine_type_similarity
    )
    score = round(score, 2)
    
    # Determine level
    level = _determine_level(score)
    
    # Generate warnings for LOW comparability
    warnings = _generate_warnings(
        body_type_a, body_type_b,
        year_a, year_b,
        engine_type_a, engine_type_b,
        level,
    )
    
    return ComparabilityResult(
        score=score,
        level=level,
        warnings=warnings,
    )


__all__ = [
    "ComparabilityLevel",
    "ComparabilityResult",
    "assess_comparability",
]