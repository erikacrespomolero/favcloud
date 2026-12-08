'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import time
from dataclasses import dataclass

import requests

from fav.config import Settings


@dataclass(frozen=True)
class WeatherReading:
    """Temperature value together with the origin of the data."""

    temperature: float
    source: str  # "live", "cache", "stale cache" or "fallback".


class WeatherService:
    """Reads the current temperature from Open-Meteo with cache and fallback."""

    API_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, settings: Settings):
        """Initializes the service.

        Args:
            settings: Application settings with location, cache and timeout values.
        """
        self._settings = settings
        self._cached_temperature = None
        self._cached_at = 0.0

    def get_current(self) -> WeatherReading:
        """Returns the current temperature, never failing.

        Returns:
            A WeatherReading from the API, the cache or the fallback value.
        """
        age = time.time() - self._cached_at
        if self._cached_temperature is not None and age < self._settings.weather_cache_seconds:
            return WeatherReading(self._cached_temperature, "cache")
        try:
            self._cached_temperature = self._fetch_temperature()
            self._cached_at = time.time()
            return WeatherReading(self._cached_temperature, "live")
        except (requests.RequestException, KeyError, ValueError):
            return self._fallback_reading()

    def _fetch_temperature(self) -> float:
        """Calls the Open-Meteo API.

        Returns:
            The current temperature in degrees Celsius.
        """
        response = requests.get(
            self.API_URL,
            params={"latitude": self._settings.latitude,
                    "longitude": self._settings.longitude,
                    "current": "temperature_2m"},
            timeout=self._settings.weather_timeout_seconds)
        response.raise_for_status()
        return float(response.json()["current"]["temperature_2m"])

    def _fallback_reading(self) -> WeatherReading:
        """Builds a reading when the API is unavailable.

        Returns:
            The last known temperature or the configured default value.
        """
        if self._cached_temperature is not None:
            return WeatherReading(self._cached_temperature, "stale cache")
        return WeatherReading(self._settings.fallback_temperature, "fallback")
