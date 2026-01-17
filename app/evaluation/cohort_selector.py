from __future__ import annotations

from typing import List

from ..extensions import db
from ..models import Car


class CohortSelector:
    """Selects comparable vehicles for cohort-based normalization."""

    YEAR_RANGE = 5  # |year − c.year| ≤ 5

    def select_cohort(self, car: Car) -> List[Car]:
        """Return list of cars in the same cohort as `car`.

        Cohort definition:
            - Same body_type
            - Same engine_type
            - Year within ±YEAR_RANGE

        The evaluated car itself is excluded.
        """
        min_year = car.year - self.YEAR_RANGE
        max_year = car.year + self.YEAR_RANGE

        return (
            db.session.query(Car)
            .filter(Car.body_type == car.body_type)
            .filter(Car.engine_type == car.engine_type)
            .filter(Car.year >= min_year, Car.year <= max_year)
            .filter(Car.id != car.id)
            .all()
        )


__all__ = ['CohortSelector']
