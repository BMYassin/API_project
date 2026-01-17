"""
Models package — import models to ensure they are registered with SQLAlchemy
so that `db.create_all()` picks them up at application startup.
"""
from .car import Car
from .performance_data import PerformanceData
from .safety_data import SafetyData
from .administrator import Administrator
from .refresh_token import RefreshToken
from .revoked_token import RevokedToken

__all__ = ['Car', 'PerformanceData', 'SafetyData', 'Administrator', 'RefreshToken', 'RevokedToken']
