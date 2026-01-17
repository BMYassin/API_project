from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


class NHTSAClientError(RuntimeError):
	pass


@dataclass(frozen=True)
class NHTSAClient:
	# Safety Ratings API (crash test data) - uses path parameters
	safety_ratings_url: str
	# VPIC API (vehicle validation) - uses different endpoint structure
	vpic_url: str
	timeout_seconds: float = 10.0

	def get_safety_ratings(self, make: str, model: str, year: int) -> Dict[str, Any]:
		if not make or not model or not year:
			raise NHTSAClientError('missing_make_model_year')

		# Pre-validate against VPIC so we avoid pointless SafetyRatings calls
		try:
			valid = self.is_valid_vehicle(make=make, model=model, year=year)
		except NHTSAClientError:
			# pass through VPIC failures as-is
			raise

		if not valid:
			raise NHTSAClientError('vehicle_not_recognized')

		vehicle_id = self._lookup_vehicle_id(make=make, model=model, year=year)
		details = self._get_vehicle_safety_details(vehicle_id)

		return {
			'vehicle_id': vehicle_id,
			'overall_rating': _parse_int(details.get('OverallRating')),
			'frontal_rating': _parse_int(details.get('FrontCrashDriversideRating')),
			'side_rating': _parse_int(details.get('SideCrashDriversideRating')),
			'rollover_rating': _parse_int(details.get('RolloverRating')),
			'raw': details,
		}


	def _lookup_vehicle_id(self, make: str, model: str, year: int) -> int:
		"""Look up vehicle ID from Safety Ratings API.
		
		First tries exact model name match, then falls back to searching
		all models for the make/year and finding a partial match.
		"""
		from urllib.parse import quote
		base = self.safety_ratings_url.rstrip('/')
		
		# First try exact model name match
		url = f"{base}/modelyear/{year}/make/{quote(make)}/model/{quote(model)}"
		payload = self._get_json(url)
		results = payload.get('Results', [])
		
		# Look for a valid VehicleId in results
		if isinstance(results, list):
			for item in results:
				if isinstance(item, dict):
					vehicle_id_int = _parse_int(item.get('VehicleId'))
					if vehicle_id_int and vehicle_id_int > 0:
						return vehicle_id_int
		
		# Exact match didn't work - try getting all models for make/year
		# and find one that contains our model name (fuzzy match)
		url_all = f"{base}/modelyear/{year}/make/{quote(make)}"
		payload_all = self._get_json(url_all)
		all_results = payload_all.get('Results', [])
		
		if not isinstance(all_results, list) or not all_results:
			raise NHTSAClientError('no_results')
		
		# Normalize model for matching
		target = model.lower().strip()
		target_squashed = target.replace(' ', '').replace('-', '')
		
		# Find models that contain our search term
		matching_models = []
		for item in all_results:
			if not isinstance(item, dict):
				continue
			nhtsa_model = item.get('Model', '')
			if not isinstance(nhtsa_model, str):
				continue
			
			nhtsa_lower = nhtsa_model.lower().strip()
			nhtsa_squashed = nhtsa_lower.replace(' ', '').replace('-', '')
			
			# Check if our model is contained in NHTSA model name
			# e.g., "accord" matches "ACCORD SEDAN"
			if target in nhtsa_lower or target_squashed in nhtsa_squashed:
				matching_models.append(nhtsa_model)
		
		# Try each matching model to find one with valid VehicleId
		for match_model in matching_models:
			url_match = f"{base}/modelyear/{year}/make/{quote(make)}/model/{quote(match_model)}"
			try:
				payload_match = self._get_json(url_match)
				match_results = payload_match.get('Results', [])
				if isinstance(match_results, list):
					for item in match_results:
						if isinstance(item, dict):
							vehicle_id_int = _parse_int(item.get('VehicleId'))
							if vehicle_id_int and vehicle_id_int > 0:
								return vehicle_id_int
			except NHTSAClientError:
				# Try next match if this one fails
				continue
		
		raise NHTSAClientError('missing_vehicle_id')

	def _get_vehicle_safety_details(self, vehicle_id: int) -> Dict[str, Any]:
		base = self.safety_ratings_url.rstrip('/')
		url = f"{base}/VehicleId/{vehicle_id}"
		payload = self._get_json(url)
		results = payload.get('Results')
		if not isinstance(results, list) or not results or not isinstance(results[0], dict):
			raise NHTSAClientError('invalid_vehicle_details')
		return results[0]

	def _get_json(self, url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
		try:
			response = requests.get(url, params=params, timeout=self.timeout_seconds)
			response.raise_for_status()
		except requests.RequestException as exc:
			raise NHTSAClientError('request_failed') from exc

		try:
			payload = response.json()
		except ValueError as exc:
			raise NHTSAClientError('invalid_json') from exc

		if not isinstance(payload, dict):
			raise NHTSAClientError('invalid_response_shape')
		return payload

	def is_valid_vehicle(self, make: str, model: str, year: int) -> bool:
		"""Check VPIC to see if NHTSA recognizes this (make, model, year).

		Returns True if an exact (case-insensitive, stripped) match is found
		among VPIC Model_Name values. Returns False if VPIC returns an empty
		Results list (meaning NHTSA has no record). Raises NHTSAClientError
		with code 'vpic_lookup_failed' on request/parse/shape errors.
		"""
		if not make or not model or not year:
			raise NHTSAClientError('missing_make_model_year')

		# VPIC uses different URL structure than Safety Ratings
		from urllib.parse import quote
		base = self.vpic_url.rstrip('/')
		url = f"{base}/vehicles/GetModelsForMakeYear/make/{quote(make)}/modelyear/{year}"
		params = {'format': 'json'}

		try:
			resp = requests.get(url, params=params, timeout=self.timeout_seconds)
			resp.raise_for_status()
		except requests.RequestException as exc:
			raise NHTSAClientError('vpic_lookup_failed') from exc

		try:
			payload = resp.json()
		except ValueError as exc:
			raise NHTSAClientError('vpic_lookup_failed') from exc

		if not isinstance(payload, dict):
			raise NHTSAClientError('vpic_lookup_failed')

		results = payload.get('Results')
		if not isinstance(results, list):
			raise NHTSAClientError('vpic_lookup_failed')

		# Empty results means NHTSA doesn't know this make/year
		if not results:
			return False

		# Collect model names safely
		model_names = []
		for item in results:
			if isinstance(item, dict):
				name = item.get('Model_Name')
				if isinstance(name, str):
					model_names.append(name)

		if not model_names:
			# VPIC returned entries but none had Model_Name
			raise NHTSAClientError('vpic_lookup_failed')

		target = model.lower().strip()
		# Exact normalized match
		for m in model_names:
			if m.lower().strip() == target:
				return True

		# Fallback: compare after removing spaces and hyphens (simple normalization)
		def squash(s: str) -> str:
			return s.replace(' ', '').replace('-', '').lower().strip()

		target_s = squash(model)
		for m in model_names:
			if squash(m) == target_s:
				return True

		return False


def _parse_int(value: Any) -> Optional[int]:
	if value is None:
		return None
	if isinstance(value, int):
		return value
	if isinstance(value, str):
		cleaned = value.strip()
		if not cleaned:
			return None
		try:
			return int(cleaned)
		except ValueError:
			return None
	return None


__all__ = ['NHTSAClient', 'NHTSAClientError']
