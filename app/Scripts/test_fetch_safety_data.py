"""
==============================================================================
DEV / TEST SCRIPT ONLY — test_fetch_safety_data.py
==============================================================================

Purpose:
    Explicitly populate the safety_data table by iterating over ALL Car
    records in the database and calling SafetyDataService.get_for_car(car).

Usage:
    python -m app.Scripts.test_fetch_safety_data

Notes:
    - This script is idempotent and safe to re-run.
    - It does NOT run automatically on app startup.
    - Errors do NOT stop the loop; all cars are processed.
    - For development / demo purposes only.
==============================================================================
"""
from typing import Optional

from app import create_app
from app.extensions import db
from app.models import Car
from app.services.safety_data_service import (
    SafetyDataService,
    SafetyDataUnavailableError,
)


def fetch_safety_data(limit: Optional[int] = None) -> None:
    """Fetch and store safety data for all cars in the database.

    Args:
        limit: Optional cap on number of cars to process (default: None = all).
    """
    service = SafetyDataService()

    query = db.session.query(Car)
    if limit is not None:
        query = query.limit(limit)
    cars = query.all()

    total = len(cars)
    success_count = 0
    skip_count = 0

    print(f"\nProcessing {total} car(s)...\n")
    print("-" * 60)

    for car in cars:
        label = f"{car.brand} {car.model} {car.year}"
        print(f"Fetching: {label}")

        try:
            sd = service.get_for_car(car)
            overall = sd.overall_rating if sd else None
            print(f"[OK] {label} → SafetyData stored (overall={overall})\n")
            success_count += 1
        except SafetyDataUnavailableError as exc:
            # Extract the real underlying reason if available
            if exc.__cause__:
                reason = str(exc.__cause__)
            else:
                reason = str(exc.args[0]) if exc.args else "unknown"
            print(f"[SKIP] {label} → {reason}\n")
            skip_count += 1
        except Exception as exc:
            # Catch-all for any unexpected errors; keep processing
            print(f"[ERROR] {label} → {exc}\n")
            skip_count += 1

    print("-" * 60)
    print("\nSummary")
    print("-------")
    print(f"Total cars processed: {total}")
    print(f"Safety data stored:   {success_count}")
    print(f"Skipped:              {skip_count}\n")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        fetch_safety_data()
