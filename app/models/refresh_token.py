"""
RefreshToken model — persistent refresh tokens for administrators.

Used to support revocation and rotation of refresh tokens.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey

from ..extensions import db


class RefreshToken(db.Model):
    __tablename__ = 'refresh_token'

    id = Column(Integer, primary_key=True)
    admin_id = Column(Integer, ForeignKey('administrator.id'), nullable=False)
    token_jti = Column(String(128), unique=True, nullable=False)
    is_revoked = Column(Boolean, nullable=False, default=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<RefreshToken id={self.id} admin_id={self.admin_id} jti={self.token_jti}>"


__all__ = ['RefreshToken']
