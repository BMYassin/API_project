"""SafetyData model.

Represents cached NHTSA safety ratings associated one-to-one with a Car.
No business logic, no external API calls.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship

from ..extensions import db


class SafetyData(db.Model):
	__tablename__ = 'safety_data'

	id = Column(Integer, primary_key=True)
	car_id = Column(Integer, ForeignKey('car.id'), unique=True, nullable=False)

	# Cached rating values from external sources (nullable)
	overall_rating = Column(Integer, nullable=True)
	frontal_rating = Column(Integer, nullable=True)
	side_rating = Column(Integer, nullable=True)
	rollover_rating = Column(Integer, nullable=True)
	source = Column(String, nullable=True)
	fetched_at = Column(DateTime, nullable=False, default=datetime.utcnow)

	# Relationship back to Car (one-to-one)
	car = relationship('Car', back_populates='safety_data', uselist=False)

	def __repr__(self) -> str:
		return f"<SafetyData id={self.id} car_id={self.car_id} overall={self.overall_rating}>"


__all__ = ['SafetyData']
