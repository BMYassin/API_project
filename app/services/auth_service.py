"""
AuthService — business logic for authentication only.

Handles registration, login, refresh, logout, reset password, delete account.
Uses repositories; no HTTP or request logic here.
"""
from datetime import datetime, timedelta
from typing import Optional, Tuple

from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token

from ..security.passwords import pwd_context

from ..extensions import db
from ..models import Administrator
from ..repositories import (
    RefreshTokenRepository,
    RevokedTokenRepository,
    AdministratorRepository,
)


class AuthService:
    def __init__(self):
        self.admin_repo = AdministratorRepository()
        self.rt_repo = RefreshTokenRepository()
        self.revoked_repo = RevokedTokenRepository()

    def register_admin(self, username: str, email: str, password: str, creator_admin_id: Optional[int] = None) -> Administrator:
        # Allow bootstrap: if no admins exist, permit unauthenticated creation
        any_admin = db.session.query(Administrator).first()
        if any_admin and creator_admin_id is None:
            raise ValueError('Admin registration requires existing admin authentication')

        # enforce uniqueness
        existing = self.admin_repo.get_by_username_or_email(username=username, email=email)
        if existing:
            raise ValueError('Username or email already exists')

        pw_hash = pwd_context.hash(password)
        admin = self.admin_repo.create({'username': username, 'email': email, 'password_hash': pw_hash})
        return admin

    def login(self, username_or_email: str, password: str) -> Tuple[str, str, int]:
        admin = self.admin_repo.get_by_username_or_email(username=username_or_email, email=username_or_email)
        if not admin:
            raise ValueError('invalid_credentials')
        if not pwd_context.verify(password, admin.password_hash):
            raise ValueError('invalid_credentials')

        access_token = create_access_token(identity=str(admin.id))
        refresh_token = create_refresh_token(identity=str(admin.id))


        # Persist refresh token record (store jti and expiry)
        decoded = decode_token(refresh_token)
        jti = decoded.get('jti')
        expires_delta = current_app.config.get('JWT_REFRESH_TOKEN_EXPIRES')
        expires_at = datetime.utcnow() + (expires_delta if isinstance(expires_delta, timedelta) else timedelta(days=7))
        self.rt_repo.create(admin.id, jti, expires_at)

        # return tokens and access expiry seconds
        access_expires = current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES')
        expires_seconds = int(access_expires.total_seconds()) if isinstance(access_expires, timedelta) else 600
        return access_token, refresh_token, expires_seconds

    def refresh(self, refresh_jwt) -> Tuple[str, str, int]:
        # `refresh_jwt` is the raw refresh token string
        decoded = decode_token(refresh_jwt)
        jti_old = decoded.get('jti')
        admin_id = decoded.get('sub')
        # validate stored refresh token
        stored = self.rt_repo.get_by_jti(jti_old)
        if not stored or stored.is_revoked:
            raise ValueError('revoked_or_invalid_refresh')
        # revoke old refresh token
        self.rt_repo.revoke_by_jti(jti_old)
        self.revoked_repo.revoke(jti_old, 'refresh', stored.expires_at)

        # issue new tokens
        access_token = create_access_token(identity=admin_id)
        new_refresh = create_refresh_token(identity=admin_id)
        decoded_new = decode_token(new_refresh)
        jti_new = decoded_new.get('jti')
        expires_delta = current_app.config.get('JWT_REFRESH_TOKEN_EXPIRES')
        expires_at = datetime.utcnow() + (expires_delta if isinstance(expires_delta, timedelta) else timedelta(days=7))
        self.rt_repo.create(admin_id, jti_new, expires_at)

        access_expires = current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES')
        expires_seconds = int(access_expires.total_seconds()) if isinstance(access_expires, timedelta) else 600
        return access_token, new_refresh, expires_seconds

    def logout(self, access_jti: str, refresh_jti: Optional[str] = None) -> None:
        # revoke access token by adding to revoked list
        self.revoked_repo.revoke(access_jti, 'access')
        if refresh_jti:
            self.rt_repo.revoke_by_jti(refresh_jti)
            self.revoked_repo.revoke(refresh_jti, 'refresh')

    def reset_password(self, admin_id: int, old_password: str, new_password: str) -> bool:
        admin = self.admin_repo.get_by_id(admin_id)
        if not admin:
            raise ValueError('not_found')
        if not pwd_context.verify(old_password, admin.password_hash):
            raise ValueError('invalid_credentials')
        admin.password_hash = pwd_context.hash(new_password)
        db.session.add(admin)
        db.session.commit()
        return True

    def delete_account(self, admin_id: int) -> bool:
        # revoke all refresh tokens and delete admin
        self.rt_repo.revoke_all_for_admin(admin_id)
        admin = self.admin_repo.get_by_id(admin_id)
        if not admin:
            return False
        # remove admin
        db.session.delete(admin)
        db.session.commit()
        return True


__all__ = ['AuthService']
