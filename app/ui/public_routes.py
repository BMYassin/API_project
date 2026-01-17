"""Public UI routes (read-only).

Renders templates for the public-facing car evaluation interface.
All data fetching is performed client-side via JavaScript.
"""
from flask import Blueprint, render_template, redirect, url_for

bp = Blueprint('public', __name__, template_folder='../templates/public')


@bp.route('/')
def home():
    """Redirect root to cars listing."""
    return redirect(url_for('public.cars'))


@bp.route('/cars')
def cars():
    """GET /cars — Car listing page."""
    return render_template('public/index.html')


@bp.route('/cars/<int:car_id>')
def car_detail(car_id: int):
    """GET /cars/<id> — Single car detail page."""
    return render_template('public/car_detail.html', car_id=car_id)


@bp.route('/cars/<int:car_id>/evaluation')
def evaluation(car_id: int):
    """GET /cars/<id>/evaluation — Car evaluation page."""
    return render_template('public/evaluation.html', car_id=car_id)


@bp.route('/compare')
def compare():
    """GET /compare — Car comparison page."""
    return render_template('public/comparison.html')


@bp.route('/filters')
def filters():
    """GET /filters — Car filtering page."""
    return render_template('public/filters.html')


__all__ = ['bp']
