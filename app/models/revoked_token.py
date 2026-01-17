"""
RevokedToken model — token revocation list (blacklist).

Stores revoked JTIs until token expiration to block usage.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime

from ..extensions import db


class RevokedToken(db.Model):
    __tablename__ = 'revoked_token'

    id = Column(Integer, primary_key=True)
    token_jti = Column(String(128), unique=True, nullable=False)
    token_type = Column(String(20), nullable=False)
    revoked_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<RevokedToken jti={self.token_jti} type={self.token_type}>"


__all__ = ['RevokedToken']
