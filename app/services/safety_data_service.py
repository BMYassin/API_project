from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from flask import current_app

from ..external.nhtsa_client import NHTSAClient, NHTSAClientError
from ..models import Car, SafetyData
from ..repositories import SafetyDataRepository


class SafetyDataUnavailableError(RuntimeError):
	pass


@dataclass
class SafetyDataService:
	"""Internal safety data access point.

	Decides between cached SafetyData and live NHTSA calls, enforcing TTL and
	providing fallback behavior when NHTSA is unavailable.
	"""

	repo: SafetyDataRepository = SafetyDataRepository()

	def get_for_car(self, car: Car) -> SafetyData:
		cached = self.repo.get_by_car_id(car.id)
		if cached and self._is_fresh(cached):
			return cached

		try:
			ratings = self._client().get_safety_ratings(make=car.brand, model=car.model, year=car.year)
			data = {
				'overall_rating': ratings.get('overall_rating'),
				'frontal_rating': ratings.get('frontal_rating'),
				'side_rating': ratings.get('side_rating'),
				'rollover_rating': ratings.get('rollover_rating'),
				'source': 'NHTSA',
				'fetched_at': datetime.utcnow(),
			}

			return self.repo.create_or_update(car.id, data)
		except NHTSAClientError as exc:
			if cached:
				return cached
			code = exc.args[0] if exc.args else ''
			if code == 'vehicle_not_recognized':
				raise SafetyDataUnavailableError('vehicle_not_recognized')
			# any other NHTSA client error means NHTSA is unavailable/unreliable
			raise SafetyDataUnavailableError('nhtsa_unavailable')
		except Exception:
			if cached:
				return cached
			raise SafetyDataUnavailableError('nhtsa_unavailable')

	def _client(self) -> NHTSAClient:
		safety_url = current_app.config.get('NHTSA_SAFETY_RATINGS_URL', 'https://api.nhtsa.gov/SafetyRatings')
		vpic_url = current_app.config.get('NHTSA_VPIC_URL', 'https://vpic.nhtsa.dot.gov/api')
		return NHTSAClient(safety_ratings_url=safety_url, vpic_url=vpic_url)

	def _is_fresh(self, safety_data: SafetyData) -> bool:
		ttl_hours = current_app.config.get('NHTSA_CACHE_TTL_HOURS', 24)
		fetched_at = getattr(safety_data, 'fetched_at', None)
		if not fetched_at:
			return False
		return datetime.utcnow() - fetched_at <= timedelta(hours=float(ttl_hours))


__all__ = ['SafetyDataService', 'SafetyDataUnavailableError']
