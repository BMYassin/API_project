"""
Car repository — encapsulates persistence for `Car` and related entities.

Contains only basic CRUD and relationship wiring. No business logic.
"""
from typing import Optional, Dict, Any

from ..extensions import db
from ..models import Car, PerformanceData, SafetyData


class CarRepository:
    """Repository for Car persistence operations."""

    def get_all(self, sort_by: str = None, order: str = 'asc'):
        """Get all cars with optional sorting.
        
        Args:
            sort_by: Field to sort by (currently only 'price' supported)
            order: Sort order ('asc' or 'desc')
        
        Returns:
            List of Car objects
        """
        query = db.session.query(Car)
        
        if sort_by == 'price':
            if order == 'desc':
                query = query.order_by(Car.price.desc())
            else:
                query = query.order_by(Car.price.asc())
        
        return query.all()

    def get_by_id(self, car_id: int) -> Optional[Car]:
        return db.session.get(Car, car_id)

    def create(self, data: Dict[str, Any], performance_data: Optional[Dict[str, Any]] = None,
               safety_data: Optional[Dict[str, Any]] = None) -> Car:
        car = Car(**data)

        if performance_data:
            car.performance_data = PerformanceData(**performance_data)

        if safety_data:
            car.safety_data = SafetyData(**safety_data)

        db.session.add(car)
        db.session.commit()
        return car

    def update(self, car_id: int, data: Dict[str, Any]) -> Optional[Car]:
        car = self.get_by_id(car_id)
        if not car:
            return None

        # Allow nested updates for related cached data if provided
        perf = data.pop('performance_data', None)
        safety = data.pop('safety_data', None)

        for key, value in data.items():
            if hasattr(car, key):
                setattr(car, key, value)

        if perf is not None:
            if car.performance_data is None:
                car.performance_data = PerformanceData(**perf)
            else:
                for k, v in perf.items():
                    if hasattr(car.performance_data, k):
                        setattr(car.performance_data, k, v)

        if safety is not None:
            if car.safety_data is None:
                car.safety_data = SafetyData(**safety)
            else:
                for k, v in safety.items():
                    if hasattr(car.safety_data, k):
                        setattr(car.safety_data, k, v)

        db.session.add(car)
        db.session.commit()
        return car

    def delete(self, car_id: int) -> bool:
        car = self.get_by_id(car_id)
        if not car:
            return False
        db.session.delete(car)
        db.session.commit()
        return True


__all__ = ['CarRepository']
