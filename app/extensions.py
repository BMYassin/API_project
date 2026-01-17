from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# SQLAlchemy instance used across the application. Do not access
# app configuration here; initialization is performed in the
# application factory / database initializer.
db = SQLAlchemy()

# JWT manager instance (initialized in the application factory)
jwt = JWTManager()


__all__ = ['db', 'jwt']
