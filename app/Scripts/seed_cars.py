"""
Seed script for Car table.

Run this script to populate the database with test Car records.
WARNING: This script deletes all existing Car records before inserting new ones.
Run only on a development/test database.
"""

from app.extensions import db
from app.models import Car


def seed_cars():
    """Seed the database with Car records for testing comparison logic."""

    # Clear existing cars
    Car.query.delete()
    db.session.commit()

    cars = [
        # =============================================================
        # GROUP 1: Sedans (petrol)
        # =============================================================
        Car(
            brand="Toyota",
            model="Camry",
            year=2024,
            body_type="sedan",
            engine_type="petrol",
            price=28000,
            horsepower=203,
            torque=184,
        ),
        Car(
            brand="Honda",
            model="Accord",
            year=2024,
            body_type="sedan",
            engine_type="petrol",
            price=29000,
            horsepower=192,
            torque=192,
        ),
        Car(
            brand="Nissan",
            model="Altima",
            year=2023,
            body_type="sedan",
            engine_type="petrol",
            price=27000,
            horsepower=188,
            torque=180,
        ),
        Car(
            brand="Mazda",
            model="Mazda6",
            year=2023,
            body_type="sedan",
            engine_type="petrol",
            price=26000,
            horsepower=187,
            torque=186,
        ),
        Car(
            brand="Hyundai",
            model="Sonata",
            year=2024,
            body_type="sedan",
            engine_type="petrol",
            price=25000,
            horsepower=191,
            torque=181,
        ),
        Car(
            brand="Kia",
            model="K5",
            year=2022,
            body_type="sedan",
            engine_type="petrol",
            price=24000,
            horsepower=180,
            torque=175,
        ),
        Car(
            brand="Volkswagen",
            model="Passat",
            year=2022,
            body_type="sedan",
            engine_type="petrol",
            price=27000,
            horsepower=174,
            torque=184,
        ),
        Car(
            brand="Subaru",
            model="Legacy",
            year=2023,
            body_type="sedan",
            engine_type="petrol",
            price=26500,
            horsepower=182,
            torque=176,
        ),

        # =============================================================
        # GROUP 2: SUVs (petrol)
        # =============================================================
        Car(
            brand="Toyota",
            model="RAV4",
            year=2024,
            body_type="suv",
            engine_type="petrol",
            price=32000,
            horsepower=203,
            torque=184,
        ),
        Car(
            brand="Honda",
            model="CR-V",
            year=2024,
            body_type="suv",
            engine_type="petrol",
            price=33000,
            horsepower=190,
            torque=179,
        ),
        Car(
            brand="Nissan",
            model="Rogue",
            year=2023,
            body_type="suv",
            engine_type="petrol",
            price=31000,
            horsepower=181,
            torque=181,
        ),
        Car(
            brand="Mazda",
            model="CX-5",
            year=2023,
            body_type="suv",
            engine_type="petrol",
            price=31500,
            horsepower=187,
            torque=186,
        ),
        Car(
            brand="Hyundai",
            model="Tucson",
            year=2022,
            body_type="suv",
            engine_type="petrol",
            price=30000,
            horsepower=187,
            torque=178,
        ),
        Car(
            brand="Kia",
            model="Sportage",
            year=2024,
            body_type="suv",
            engine_type="petrol",
            price=30500,
            horsepower=187,
            torque=178,
        ),
        Car(
            brand="Ford",
            model="Escape",
            year=2021,
            body_type="suv",
            engine_type="petrol",
            price=29500,
            horsepower=181,
            torque=190,
        ),
        Car(
            brand="Chevrolet",
            model="Equinox",
            year=2023,
            body_type="suv",
            engine_type="petrol",
            price=29000,
            horsepower=175,
            torque=203,
        ),

        # =============================================================
        # GROUP 3: Electric SUVs
        # =============================================================
        Car(
            brand="Tesla",
            model="Model Y",
            year=2024,
            body_type="suv",
            engine_type="electric",
            price=52000,
            horsepower=384,
            torque=375,
        ),
        Car(
            brand="Ford",
            model="Mustang Mach-E",
            year=2024,
            body_type="suv",
            engine_type="electric",
            price=54000,
            horsepower=346,
            torque=428,
        ),
        Car(
            brand="Hyundai",
            model="Ioniq 5",
            year=2023,
            body_type="suv",
            engine_type="electric",
            price=48000,
            horsepower=320,
            torque=446,
        ),
        Car(
            brand="Kia",
            model="EV6",
            year=2023,
            body_type="suv",
            engine_type="electric",
            price=49000,
            horsepower=320,
            torque=446,
        ),
        Car(
            brand="Volkswagen",
            model="ID.4",
            year=2024,
            body_type="suv",
            engine_type="electric",
            price=47000,
            horsepower=295,
            torque=339,
        ),
        Car(
            brand="Chevrolet",
            model="Bolt EUV",
            year=2022,
            body_type="suv",
            engine_type="electric",
            price=43000,
            horsepower=200,
            torque=266,
        ),

        # =============================================================
        # GROUP 4: Hatchbacks
        # =============================================================
        Car(
            brand="Volkswagen",
            model="Golf",
            year=2024,
            body_type="hatchback",
            engine_type="petrol",
            price=23000,
            horsepower=174,
            torque=184,
        ),
        Car(
            brand="Mazda",
            model="Mazda3",
            year=2024,
            body_type="hatchback",
            engine_type="petrol",
            price=22500,
            horsepower=191,
            torque=186,
        ),
        Car(
            brand="Honda",
            model="Civic",
            year=2023,
            body_type="hatchback",
            engine_type="petrol",
            price=24000,
            horsepower=180,
            torque=177,
        ),
        Car(
            brand="Toyota",
            model="Corolla",
            year=2023,
            body_type="hatchback",
            engine_type="petrol",
            price=22000,
            horsepower=169,
            torque=151,
        ),
        Car(
            brand="Hyundai",
            model="Elantra GT",
            year=2021,
            body_type="hatchback",
            engine_type="petrol",
            price=21000,
            horsepower=161,
            torque=150,
        ),

        # =============================================================
        # GROUP 5: Premium / edge cases
        # =============================================================
        Car(
            brand="BMW",
            model="M4",
            year=2024,
            body_type="coupe",
            engine_type="petrol",
            price=75000,
            horsepower=473,
            torque=406,
        ),
        Car(
            brand="Porsche",
            model="Taycan",
            year=2024,
            body_type="sedan",
            engine_type="electric",
            price=90000,
            horsepower=402,
            torque=475,
        ),
        Car(
            brand="Genesis",
            model="GV70",
            year=2024,
            body_type="suv",
            engine_type="petrol",
            price=55000,
            horsepower=300,
            torque=311,
        ),
    ]

    db.session.add_all(cars)
    db.session.commit()

    print(f"Seeded {len(cars)} cars successfully.")


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        seed_cars()
