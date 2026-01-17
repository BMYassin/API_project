"""
Authentication routes blueprint.

Mount at /api/v1/auth
"""
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)

from ..errors import ValidationError, AuthenticationError, AuthorizationError, ConflictError
from ..services.auth_service import AuthService

bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')
service = AuthService()


@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('usernameOrEmail')
    password = data.get('password')
    if not username or not password:
        raise ValidationError("missing_credentials", "usernameOrEmail and password required")
    try:
        access, refresh, expires = service.login(username, password)
    except ValueError:
        raise AuthenticationError("invalid_credentials", "Invalid credentials")

    return jsonify({'accessToken': access, 'refreshToken': refresh, 'tokenType': 'Bearer', 'expiresIn': expires}), 200


@bp.route('/refresh', methods=['POST'])
def refresh():
    # This endpoint expects the refresh token in the Authorization header
    # as a Bearer token (recommended by flask-jwt-extended) or
    # as JSON { "refreshToken": "..." }.
    data = request.get_json() or {}
    refresh_token = None
    auth_header = request.headers.get('Authorization', None)
    if auth_header and auth_header.startswith('Bearer '):
        refresh_token = auth_header.split(None, 1)[1].strip()
    else:
        refresh_token = data.get('refreshToken')

    if not refresh_token:
        raise ValidationError("missing_refresh_token", "Refresh token required")

    try:
        access, new_refresh, expires = service.refresh(refresh_token)
    except ValueError:
        raise AuthenticationError("invalid_refresh_token", "Invalid or revoked refresh token")

    return jsonify({'accessToken': access, 'refreshToken': new_refresh, 'tokenType': 'Bearer', 'expiresIn': expires}), 200


@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    payload = get_jwt()
    access_jti = payload.get('jti')
    data = request.get_json() or {}
    refresh_token = data.get('refreshToken')
    # If refresh token provided, extract its jti
    refresh_jti = None
    if refresh_token:
        try:
            from flask_jwt_extended import decode_token

            refresh_jti = decode_token(refresh_token).get('jti')
        except Exception:
            refresh_jti = None

    service.logout(access_jti, refresh_jti)
    return jsonify({'msg': 'logged out'}), 200


@bp.route('/register-admin', methods=['POST'])
def register_admin():
    data = request.get_json() or {}
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not password:
        raise ValidationError("missing_credentials", "username and password required")

    # Allow bootstrap if no admins exist; otherwise require auth
    from ..extensions import db
    from ..models import Administrator
    any_admin = db.session.query(Administrator).first()
    
    creator_admin_id = None
    if any_admin:
        # require admin auth for additional registrations - verify the JWT
        from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
        try:
            verify_jwt_in_request()
            creator_admin_id = int(get_jwt_identity())
        except Exception:
            raise AuthorizationError("admin_auth_required", "Admin auth required to register additional admins")
    
    try:
        admin = service.register_admin(username, email, password, creator_admin_id=creator_admin_id)
    except ValueError as e:
        raise ConflictError("registration_failed", str(e))

    return jsonify({'id': admin.id, 'username': admin.username, 'email': admin.email}), 201


@bp.route('/reset-password', methods=['PUT'])
@jwt_required()
def reset_password():
    identity = get_jwt_identity()
    data = request.get_json() or {}
    old = data.get('oldPassword')
    new = data.get('newPassword')
    if not old or not new:
        raise ValidationError("missing_passwords", "oldPassword and newPassword required")
    try:
        service.reset_password(identity, old, new)
    except ValueError as e:
        raise AuthenticationError("password_reset_failed", str(e))
    return jsonify({'msg': 'password updated'}), 200


@bp.route('/delete-account', methods=['DELETE'])
@jwt_required()
def delete_account():
    identity = get_jwt_identity()
    try:
        service.delete_account(identity)
    except Exception:
        raise ValidationError("delete_failed", "Account deletion failed")
    return jsonify({'msg': 'deleted'}), 200
