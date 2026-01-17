"""
Seed script for PerformanceData table.

Run this script to populate the database with PerformanceData records
for all existing Car records created by seed_cars.py.

WARNING: This script deletes all existing PerformanceData records before inserting new ones.
Run only on a development/test database.
"""

from app.extensions import db
from app.models import Car, PerformanceData


# Performance data keyed by (brand, model, year)
# Format: (acceleration_0_60_seconds, top_speed_mph, fuel_consumption_mpg)
PERFORMANCE_DATA = {
    # =============================================================
    # GROUP 1: Sedans (petrol)
    # =============================================================
    ("Toyota", "Camry", 2024): (7.2, 135, 32),
    ("Honda", "Accord", 2024): (6.8, 137, 33),
    ("Nissan", "Altima", 2023): (7.4, 130, 31),
    ("Mazda", "Mazda6", 2023): (7.1, 132, 29),
    ("Hyundai", "Sonata", 2024): (7.3, 133, 32),
    ("Kia", "K5", 2022): (7.5, 130, 31),
    ("Volkswagen", "Passat", 2022): (7.8, 128, 30),
    ("Subaru", "Legacy", 2023): (7.6, 130, 30),

    # =============================================================
    # GROUP 2: SUVs (petrol)
    # =============================================================
    ("Toyota", "RAV4", 2024): (8.1, 120, 30),
    ("Honda", "CR-V", 2024): (7.9, 124, 31),
    ("Nissan", "Rogue", 2023): (8.5, 118, 30),
    ("Mazda", "CX-5", 2023): (7.8, 125, 28),
    ("Hyundai", "Tucson", 2022): (8.2, 122, 29),
    ("Kia", "Sportage", 2024): (8.0, 123, 29),
    ("Ford", "Escape", 2021): (8.4, 120, 28),
    ("Chevrolet", "Equinox", 2023): (8.6, 118, 28),

    # =============================================================
    # GROUP 3: Electric SUVs
    # =============================================================
    ("Tesla", "Model Y", 2024): (4.8, 135, 122),  # MPGe for electric
    ("Ford", "Mustang Mach-E", 2024): (5.2, 130, 100),
    ("Hyundai", "Ioniq 5", 2023): (5.0, 115, 114),
    ("Kia", "EV6", 2023): (5.1, 117, 117),
    ("Volkswagen", "ID.4", 2024): (5.8, 112, 107),
    ("Chevrolet", "Bolt EUV", 2022): (6.5, 93, 115),

    # =============================================================
    # GROUP 4: Hatchbacks
    # =============================================================
    ("Volkswagen", "Golf", 2024): (7.5, 127, 32),
    ("Mazda", "Mazda3", 2024): (7.2, 130, 31),
    ("Honda", "Civic", 2023): (7.0, 128, 36),
    ("Toyota", "Corolla", 2023): (8.2, 125, 35),
    ("Hyundai", "Elantra GT", 2021): (8.0, 122, 32),

    # =============================================================
    # GROUP 5: Premium / edge cases
    # =============================================================
    ("BMW", "M4", 2024): (3.8, 180, 21),
    ("Porsche", "Taycan", 2024): (4.0, 155, 79),  # MPGe for electric
    ("Genesis", "GV70", 2024): (5.1, 155, 24),
}


def seed_performance():
    """Seed the database with PerformanceData records for existing cars."""

    # Clear existing performance data
    PerformanceData.query.delete()
    db.session.commit()

    # Get all cars from the database
    cars = Car.query.all()

    if not cars:
        print("No cars found in database. Run seed_cars.py first.")
        return

    created_count = 0
    skipped_count = 0

    for car in cars:
        key = (car.brand, car.model, car.year)
        perf_tuple = PERFORMANCE_DATA.get(key)

        if perf_tuple:
            acceleration, top_speed, fuel_consumption = perf_tuple

            perf_data = PerformanceData(
                car_id=car.id,
                acceleration=acceleration,
                top_speed=top_speed,
                fuel_consumption=fuel_consumption,
            )
            db.session.add(perf_data)
            created_count += 1
            print(f"[OK] {car.brand} {car.model} {car.year}: "
                  f"accel={acceleration}s, top={top_speed}mph, mpg={fuel_consumption}")
        else:
            skipped_count += 1
            print(f"[SKIP] {car.brand} {car.model} {car.year}: No performance data defined")

    db.session.commit()

    print("-" * 60)
    print(f"\nSummary")
    print(f"-------")
    print(f"Total cars in database: {len(cars)}")
    print(f"Performance data created: {created_count}")
    print(f"Skipped (no data defined): {skipped_count}")


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        seed_performance()
