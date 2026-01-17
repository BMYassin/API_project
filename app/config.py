import os
from datetime import timedelta

# Base directory (project root)
BASEDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


class Config:
	"""Centralized application configuration.

	Keep values explicit and easy to extend. This class is imported
	by the application factory and used to configure Flask and
	extensions.
	"""

	# App identity
	APP_NAME = 'Academic Demo API'
	VERSION = '0.1.0'

	# Flask environment
	ENV = 'development'
	DEBUG = True

	# SQLite database (file placed at project root as `app.db`)
	SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASEDIR, 'app.db')
	SQLALCHEMY_TRACK_MODIFICATIONS = False
	SQLALCHEMY_ECHO = False

	# JWT placeholders (no auth implemented in Step 1)
	JWT_SECRET_KEY = 'replace-me-with-secure-key'
	JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)
	JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)

	# External API configuration
	# Safety Ratings API (for crash test ratings)
	NHTSA_SAFETY_RATINGS_URL = 'https://api.nhtsa.gov/SafetyRatings'
	# VPIC API (for vehicle validation - different domain!)
	NHTSA_VPIC_URL = 'https://vpic.nhtsa.dot.gov/api'
	NHTSA_CACHE_TTL_HOURS = 24

	# RapidAPI Vehicle Images (server-side only)
	RAPIDAPI_KEY = os.environ.get('RAPIDAPI_KEY', '4ee208ab99msha2ee4a1c60cfd6bp156edcjsn49d68e2e564d')
	RAPIDAPI_HOST = 'vehicle-images2.p.rapidapi.com'


__all__ = ['Config']
