"""Winner determination module.

Determines the comparison outcome between two vehicles
based on their total scores.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Literal


class Winner(Enum):
    """Comparison outcome."""
    A = "A"
    B = "B"
    TIE = "TIE"


# Tolerance for tie detection
TIE_TOLERANCE = 1e-9


@dataclass
class WinnerResult:
    """Result of winner determination."""
    winner: Winner
    delta: float

    def to_dict(self) -> dict:
        """Convert to dictionary format."""
        return {
            "winner": self.winner.value,
            "delta": self.delta,
        }


def determine_winner(
    total_score_a: float,
    total_score_b: float,
    tolerance: float = TIE_TOLERANCE,
) -> WinnerResult:
    """Determine the comparison outcome between two vehicles.
    
    Args:
        total_score_a: Total score of car A
        total_score_b: Total score of car B
        tolerance: Tolerance for tie detection (default: 1e-9)
    
    Returns:
        WinnerResult containing winner ("A", "B", or "TIE") and delta
    """
    delta = abs(total_score_a - total_score_b)
    delta = round(delta, 2)
    
    # Determine winner
    if abs(total_score_a - total_score_b) <= tolerance:
        winner = Winner.TIE
    elif total_score_a > total_score_b:
        winner = Winner.A
    else:
        winner = Winner.B
    
    return WinnerResult(
        winner=winner,
        delta=delta,
    )


__all__ = [
    "Winner",
    "WinnerResult",
    "determine_winner",
]
