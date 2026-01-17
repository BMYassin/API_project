"""Admin console UI routes.

These routes render templates only - no business logic.
All data operations happen via JavaScript calling the API.
"""
from flask import Blueprint, render_template

bp = Blueprint('admin', __name__, url_prefix='/admin')


@bp.route('/login')
def login():
    """GET /admin/login — Admin login page."""
    return render_template('admin/login.html')


@bp.route('/')
@bp.route('')
def dashboard():
    """GET /admin — Admin dashboard (requires auth via JS)."""
    return render_template('admin/dashboard.html')


@bp.route('/cars')
def cars_list():
    """GET /admin/cars — Car management list."""
    return render_template('admin/cars.html')


@bp.route('/cars/new')
def car_new():
    """GET /admin/cars/new — Create new car form."""
    return render_template('admin/car_form.html', car_id=None)


@bp.route('/cars/<int:car_id>/edit')
def car_edit(car_id: int):
    """GET /admin/cars/<id>/edit — Edit car form."""
    return render_template('admin/car_form.html', car_id=car_id)


@bp.route('/account')
def account():
    """GET /admin/account — Account management page."""
    return render_template('admin/account.html')


@bp.route('/admins/new')
def register_admin():
    """GET /admin/admins/new — Register new admin form."""
    return render_template('admin/register_admin.html')


__all__ = ['bp']
