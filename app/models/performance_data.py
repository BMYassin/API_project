"""
In performance_data.py
# Copilot:
# Implement the PerformanceData SQLAlchemy model.
# Represents raw performance metrics associated one-to-one with a Car.
# No business logic, no scoring.
"""
from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship

from ..extensions import db


class PerformanceData(db.Model):
	__tablename__ = 'performance_data'

	id = Column(Integer, primary_key=True)
	car_id = Column(Integer, ForeignKey('car.id'), unique=True, nullable=False)

	# Raw performance metrics (nullable — data may be missing)
	
	
	acceleration = Column(Float, nullable=True)  # seconds
	top_speed = Column(Float, nullable=True)  # mph/kmh depending on context
	fuel_consumption = Column(Float, nullable=True)  # combined MPG or L/100km

	# Relationship back to Car (one-to-one)
	car = relationship('Car', back_populates='performance_data', uselist=False)

	def __repr__(self) -> str:  # optional
		return f"<PerformanceData id={self.id} car_id={self.car_id}>"


__all__ = ['PerformanceData']

