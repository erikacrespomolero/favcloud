'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.config import (OCCASION_FORMALITY, OCCASION_KEYWORDS, STYLE_OFFSET,
                        WARMTH_BY_TEMPERATURE)
from fav.models import Context


class ContextParser:
    """Turns the user's free text, style and temperature into a Context.

    It is rule based; a BERT or lightweight LLM classifier can replace
    _detect_occasion without changing the rest of the system.
    """

    def parse(self, text: str, style: str, temperature: float) -> Context:
        """Interprets the situation described by the user.

        Args:
            text: Free text describing the occasion.
            style: One of the styles defined in the configuration.
            temperature: Temperature in degrees Celsius.

        Returns:
            A Context with the target formality and warmth.
        """
        occasion = self._detect_occasion(text)
        formality = OCCASION_FORMALITY[occasion] + STYLE_OFFSET[style]
        return Context(occasion=occasion, temperature=temperature,
                       target_formality=max(1, min(5, formality)),
                       target_warmth=self._target_warmth(temperature))

    def _detect_occasion(self, text: str) -> str:
        """Finds the occasion by looking for keywords.

        Args:
            text: Free text describing the occasion.

        Returns:
            The first matching occasion, or "casual" if none matches.
        """
        lowered_text = text.lower()
        for occasion, keywords in OCCASION_KEYWORDS.items():
            if any(keyword in lowered_text for keyword in keywords):
                return occasion
        return "casual"

    def _target_warmth(self, temperature: float) -> int:
        """Converts a temperature into the warmth level that suits it.

        Args:
            temperature: Temperature in degrees Celsius.

        Returns:
            A warmth level from 1 (very light) to 5 (very warm).
        """
        for minimum_temperature, warmth in WARMTH_BY_TEMPERATURE:
            if temperature >= minimum_temperature:
                return warmth
        return 5
