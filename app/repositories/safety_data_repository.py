"""
SafetyData repository — treat SafetyData as cached external information.

Provides get/create-or-update/delete operations. No external calls.
"""
from typing import Optional, Dict, Any

from ..extensions import db
from ..models import SafetyData


class SafetyDataRepository:
    """Repository for SafetyData persistence operations."""

    def get_by_car_id(self, car_id: int) -> Optional[SafetyData]:
        return db.session.query(SafetyData).filter(SafetyData.car_id == car_id).first()

    def create_or_update(self, car_id: int, data: Dict[str, Any]) -> SafetyData:
        record = self.get_by_car_id(car_id)
        if record is None:
            record = SafetyData(car_id=car_id, **data)
            db.session.add(record)
        else:
            for key, value in data.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            db.session.add(record)
        db.session.commit()
        return record

    def delete_by_id(self, record_id: int) -> bool:
        record = db.session.get(SafetyData, record_id)
        if not record:
            return False
        db.session.delete(record)
        db.session.commit()
        return True

    def delete_by_car_id(self, car_id: int) -> bool:
        record = self.get_by_car_id(car_id)
        if not record:
            return False
        db.session.delete(record)
        db.session.commit()
        return True


__all__ = ['SafetyDataRepository']
