"""
RefreshTokenRepository — persistence operations for refresh tokens.

No auth logic here; purely CRUD and revocation state.
"""
from datetime import datetime
from typing import Optional, Dict, Any

from ..extensions import db
from ..models import RefreshToken


class RefreshTokenRepository:
    def create(self, admin_id: int, token_jti: str, expires_at: datetime) -> RefreshToken:
        rt = RefreshToken(admin_id=admin_id, token_jti=token_jti, expires_at=expires_at, is_revoked=False)
        db.session.add(rt)
        db.session.commit()
        return rt

    def get_by_jti(self, jti: str) -> Optional[RefreshToken]:
        return db.session.query(RefreshToken).filter(RefreshToken.token_jti == jti).first()

    def revoke_by_jti(self, jti: str) -> bool:
        rt = self.get_by_jti(jti)
        if not rt:
            return False
        rt.is_revoked = True
        db.session.add(rt)
        db.session.commit()
        return True

    def revoke_all_for_admin(self, admin_id: int) -> int:
        rows = db.session.query(RefreshToken).filter(RefreshToken.admin_id == admin_id).update({'is_revoked': True})
        db.session.commit()
        return rows

    def delete_expired(self) -> int:
        # Optional maintenance stub: delete expired tokens
        now = datetime.utcnow()
        deleted = db.session.query(RefreshToken).filter(RefreshToken.expires_at < now).delete()
        db.session.commit()
        return deleted


__all__ = ['RefreshTokenRepository']
