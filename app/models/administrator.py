"""
In administrator.py
# Copilot:
# Implement the Administrator SQLAlchemy model.
# Used for authenticated administrative operations.
# Store credentials as hashed values only (no auth logic).
"""
from sqlalchemy import Column, Integer, String

from ..extensions import db


class Administrator(db.Model):
	__tablename__ = 'administrator'

	id = Column(Integer, primary_key=True)
	username = Column(String(80), unique=True, nullable=False)
	email = Column(String(180), unique=True, nullable=True)
	password_hash = Column(String(256), nullable=False)

	def __repr__(self) -> str:
		return f"<Administrator id={self.id} username={self.username}>"


__all__ = ['Administrator']
