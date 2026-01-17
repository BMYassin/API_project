"""Database initialization utilities.

Expose a single function that binds the SQLAlchemy instance to the
Flask app and creates the database schema (tables) at startup.
"""
from .extensions import db


def init_db(app):
	"""Bind SQLAlchemy to the provided Flask app and create tables.

	Tables are created with `db.create_all()` inside the application
	context. No seed data is added at this stage.
	"""
	db.init_app(app)
	with app.app_context():
		# Create any tables for models that may be added later.
		db.create_all()


__all__ = ['init_db']
