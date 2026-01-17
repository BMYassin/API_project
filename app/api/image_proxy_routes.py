"""Image proxy endpoint for vehicle images.

Proxies requests to RapidAPI Vehicle Images API server-side
to keep API keys secure and avoid browser CORS/rate-limit issues.
"""
import requests
from flask import Blueprint, jsonify, request, current_app

from ..errors import ValidationError

bp = Blueprint('images', __name__)


@bp.route('/images/car', methods=['GET'])
def get_car_image():
    """GET /api/v1/images/car — Fetch vehicle image via server-side proxy.

    Query Parameters:
        brand: Vehicle brand/make (required)
        model: Vehicle model (required)
        year: Vehicle year (required)

    Returns:
        { "imageUrl": "..." } or { "imageUrl": null }
    """
    brand = request.args.get('brand', '').strip()
    model = request.args.get('model', '').strip()
    year = request.args.get('year', '').strip()

    # Validate required parameters
    if not brand or not model or not year:
        raise ValidationError(
            "missing_params",
            "brand, model, and year are required parameters"
        )

    # Validate year is numeric
    try:
        year_int = int(year)
        if year_int < 1900 or year_int > 2100:
            raise ValueError()
    except ValueError:
        raise ValidationError(
            "invalid_year",
            "year must be a valid 4-digit year"
        )

    # Get API configuration
    api_key = current_app.config.get('RAPIDAPI_KEY')
    api_host = current_app.config.get('RAPIDAPI_HOST')

    if not api_key or not api_host:
        # Configuration missing - return null gracefully
        return jsonify({'imageUrl': None}), 200

    try:
        # Call RapidAPI Vehicle Images API
        url = f'https://{api_host}/vehicle_images_by_ymm'
        params = {
            'make': brand.lower(),
            'model': model.lower(),
            'year': str(year_int),
            'image_size': '500'
        }
        headers = {
            'X-RapidAPI-Key': api_key,
            'X-RapidAPI-Host': api_host
        }

        response = requests.get(url, params=params, headers=headers, timeout=10)

        # Handle rate limiting gracefully
        if response.status_code == 429:
            current_app.logger.warning(f'RapidAPI rate limit hit for {brand} {model} {year}')
            return jsonify({'imageUrl': None}), 200

        # Handle other errors gracefully
        if not response.ok:
            current_app.logger.warning(
                f'RapidAPI returned {response.status_code} for {brand} {model} {year}'
            )
            return jsonify({'imageUrl': None}), 200

        data = response.json()

        # Extract first image URL if available
        if data and isinstance(data.get('images'), list) and len(data['images']) > 0:
            return jsonify({'imageUrl': data['images'][0]}), 200

        return jsonify({'imageUrl': None}), 200

    except requests.RequestException as e:
        # Network/timeout errors - fail gracefully
        current_app.logger.warning(f'RapidAPI request failed: {e}')
        return jsonify({'imageUrl': None}), 200
    except Exception as e:
        # Unexpected errors - fail gracefully
        current_app.logger.error(f'Image proxy error: {e}')
        return jsonify({'imageUrl': None}), 200


__all__ = ['bp']
