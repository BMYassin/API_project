"""
Administrator repository — simple CRUD for Administrator model.

Stores and retrieves data only. No auth or hashing logic here.
"""
from typing import Optional, Dict, Any

from ..extensions import db
from ..models import Administrator


class AdministratorRepository:
    """Repository for Administrator persistence operations."""

    def get_by_id(self, admin_id: int) -> Optional[Administrator]:
        return db.session.get(Administrator, admin_id)

    def get_by_username_or_email(self, username: Optional[str] = None, email: Optional[str] = None) -> Optional[Administrator]:
        q = db.session.query(Administrator)
        if username:
            found = q.filter(Administrator.username == username).first()
            if found:
                return found
        if email:
            return q.filter(Administrator.email == email).first()
        return None

    def create(self, data: Dict[str, Any]) -> Administrator:
        admin = Administrator(**data)
        db.session.add(admin)
        db.session.commit()
        return admin

    def update(self, admin_id: int, data: Dict[str, Any]) -> Optional[Administrator]:
        admin = self.get_by_id(admin_id)
        if not admin:
            return None
        for key, value in data.items():
            if hasattr(admin, key):
                setattr(admin, key, value)
        db.session.add(admin)
        db.session.commit()
        return admin

    def delete(self, admin_id: int) -> bool:
        admin = self.get_by_id(admin_id)
        if not admin:
            return False
        db.session.delete(admin)
        db.session.commit()
        return True


__all__ = ['AdministratorRepository']
