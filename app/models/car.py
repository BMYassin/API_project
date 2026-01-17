"""
Car model.

Central persistent entity representing a vehicle.
Used for evaluation, comparison, and metadata queries.

No business logic.
No external API calls.
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from ..extensions import db


class Car(db.Model):
    __tablename__ = 'car'

    # ------------------------------------------------------------------
    # Primary key
    # ------------------------------------------------------------------
    id = Column(Integer, primary_key=True)

    # ------------------------------------------------------------------
    # Core identifying attributes
    # ------------------------------------------------------------------
    brand = Column(String, nullable=False)
    model = Column(String, nullable=False)
    year = Column(Integer, nullable=False)

    # ------------------------------------------------------------------
    # Structural attributes (used for cohort & comparability)
    # ------------------------------------------------------------------
    body_type = Column(String, nullable=False)
    engine_type = Column(String, nullable=False)

    # ------------------------------------------------------------------
    # Economic attribute (used for listings & metadata only)
    # ------------------------------------------------------------------
    price = Column(Integer, nullable=False)

    # ------------------------------------------------------------------
    # Optional technical specs (raw data, not scored directly)
    # ------------------------------------------------------------------
    horsepower = Column(Integer, nullable=True)
    torque = Column(Integer, nullable=True)

    # ------------------------------------------------------------------
    # Relationships (one-to-one)
    # ------------------------------------------------------------------
    performance_data = relationship(
        "PerformanceData",
        back_populates="car",
        uselist=False,
        cascade="all, delete-orphan",
    )

    safety_data = relationship(
        "SafetyData",
        back_populates="car",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # ------------------------------------------------------------------
    # Representation
    # ------------------------------------------------------------------
    def __repr__(self) -> str:
        return f"<Car id={self.id} {self.brand} {self.model} {self.year}>"



__all__ = ["Car"]
