"""Admin-only CRUD endpoints for Car entities.

Requires JWT authentication. Only Administrators may access these endpoints.
"""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..errors import ValidationError, AuthorizationError, NotFoundError
from ..extensions import db
from ..models import Car, Administrator

bp = Blueprint('car_admin', __name__)


def _require_admin():
    """Verify the current JWT identity is a valid Administrator.
    
    Raises:
        AuthorizationError: If not a valid administrator.
    """
    identity = get_jwt_identity()
    if not identity:
        raise AuthorizationError("admin_required", "Administrator access required")
    try:
        admin_id = int(identity)
    except (TypeError, ValueError):
        raise AuthorizationError("admin_required", "Administrator access required")
    admin = db.session.get(Administrator, admin_id)
    if not admin:
        raise AuthorizationError("admin_required", "Administrator access required")
    return admin


def _car_summary(car) -> dict:
    """Convert a Car to a summary dict."""
    return {
        'id': car.id,
        'brand': car.brand,
        'model': car.model,
        'year': car.year,
        'price': car.price,
        'bodyType': car.body_type,
        'engineType': car.engine_type,
        'horsepower': car.horsepower,
        'torque': car.torque,
    }


@bp.route('', methods=['POST'])
@jwt_required()
def create_car():
    """POST /api/v1/cars/admin — Create a new Car.
    
    Required fields: brand, model, year, price, bodyType, engineType
    Optional fields: horsepower, torque
    
    Returns 201 with created car summary.
    """
    _require_admin()

    data = request.get_json() or {}

    # Validate required fields
    required = ['brand', 'model', 'year', 'price', 'bodyType', 'engineType']
    missing = [f for f in required if not data.get(f)]
    if missing:
        raise ValidationError("missing_fields", f"Missing required fields: {', '.join(missing)}")

    # Validate types
    try:
        year = int(data['year'])
        price = int(data['price'])
    except (TypeError, ValueError):
        raise ValidationError("invalid_year_or_price", "Year and price must be integers")

    brand = str(data['brand']).strip()
    model = str(data['model']).strip()
    body_type = str(data['bodyType']).strip()
    engine_type = str(data['engineType']).strip()

    if not brand or not model or not body_type or not engine_type:
        raise ValidationError("empty_required_field", "Required fields cannot be empty")

    # Optional fields
    horsepower = None
    torque = None
    if data.get('horsepower') is not None:
        try:
            horsepower = int(data['horsepower'])
        except (TypeError, ValueError):
            raise ValidationError("invalid_horsepower", "Horsepower must be an integer")
    if data.get('torque') is not None:
        try:
            torque = int(data['torque'])
        except (TypeError, ValueError):
            raise ValidationError("invalid_torque", "Torque must be an integer")

    # Create car
    car = Car(
        brand=brand,
        model=model,
        year=year,
        price=price,
        body_type=body_type,
        engine_type=engine_type,
        horsepower=horsepower,
        torque=torque,
    )
    db.session.add(car)
    db.session.commit()

    return jsonify(_car_summary(car)), 201


@bp.route('/<int:car_id>', methods=['PUT'])
@jwt_required()
def update_car(car_id: int):
    """PUT /api/v1/cars/admin/<id> — Partial update of existing car.
    
    Returns 404 if car not found.
    Returns updated car summary.
    """
    _require_admin()

    car = db.session.get(Car, car_id)
    if not car:
        raise NotFoundError("car_not_found", "Car not found")

    data = request.get_json() or {}

    # Update fields if provided
    if 'brand' in data:
        brand = str(data['brand']).strip()
        if not brand:
            raise ValidationError("empty_brand", "Brand cannot be empty")
        car.brand = brand

    if 'model' in data:
        model = str(data['model']).strip()
        if not model:
            raise ValidationError("empty_model", "Model cannot be empty")
        car.model = model

    if 'year' in data:
        try:
            car.year = int(data['year'])
        except (TypeError, ValueError):
            raise ValidationError("invalid_year", "Year must be an integer")

    if 'price' in data:
        try:
            car.price = int(data['price'])
        except (TypeError, ValueError):
            raise ValidationError("invalid_price", "Price must be an integer")

    if 'bodyType' in data:
        body_type = str(data['bodyType']).strip()
        if not body_type:
            raise ValidationError("empty_bodyType", "Body type cannot be empty")
        car.body_type = body_type

    if 'engineType' in data:
        engine_type = str(data['engineType']).strip()
        if not engine_type:
            raise ValidationError("empty_engineType", "Engine type cannot be empty")
        car.engine_type = engine_type

    if 'horsepower' in data:
        if data['horsepower'] is None:
            car.horsepower = None
        else:
            try:
                car.horsepower = int(data['horsepower'])
            except (TypeError, ValueError):
                raise ValidationError("invalid_horsepower", "Horsepower must be an integer")

    if 'torque' in data:
        if data['torque'] is None:
            car.torque = None
        else:
            try:
                car.torque = int(data['torque'])
            except (TypeError, ValueError):
                raise ValidationError("invalid_torque", "Torque must be an integer")

    db.session.add(car)
    db.session.commit()

    return jsonify(_car_summary(car)), 200


@bp.route('/<int:car_id>', methods=['DELETE'])
@jwt_required()
def delete_car(car_id: int):
    """DELETE /api/v1/cars/admin/<id> — Delete a car.
    
    Returns 204 on success.
    Returns 404 if car not found.
    """
    _require_admin()

    car = db.session.get(Car, car_id)
    if not car:
        raise NotFoundError("car_not_found", "Car not found")

    db.session.delete(car)
    db.session.commit()

    return '', 204


__all__ = ['bp']
