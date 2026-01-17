"""
RevokedTokenRepository — manage revocation blacklist.

Provides simple checks and revocation persistence.
"""
from datetime import datetime
from typing import Optional

from ..extensions import db
from ..models import RevokedToken


class RevokedTokenRepository:
    def is_revoked(self, jti: str) -> bool:
        return db.session.query(RevokedToken).filter(RevokedToken.token_jti == jti).first() is not None

    def revoke(self, jti: str, token_type: str, expires_at: Optional[datetime] = None) -> RevokedToken:
        rt = RevokedToken(token_jti=jti, token_type=token_type, revoked_at=datetime.utcnow(), expires_at=expires_at)
        db.session.add(rt)
        db.session.commit()
        return rt

    def delete_expired(self) -> int:
        now = datetime.utcnow()
        deleted = db.session.query(RevokedToken).filter(RevokedToken.expires_at != None, RevokedToken.expires_at < now).delete()
        db.session.commit()
        return deleted


__all__ = ['RevokedTokenRepository']
