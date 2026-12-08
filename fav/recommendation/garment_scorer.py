'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.models import Context, Garment


class GarmentScorer:
    """Content-based score: how well a garment fits the requested context."""

    def score(self, garment: Garment, context: Context) -> float:
        """Computes the content-based score of a garment.

        Args:
            garment: Garment to evaluate.
            context: Interpreted request of the user.

        Returns:
            A value between 0 (poor fit) and 1 (perfect fit).
        """
        formality_fit = 1 - abs(garment.formality - context.target_formality) / 4
        warmth_fit = 1 - abs(garment.warmth - context.target_warmth) / 4
        return (formality_fit + warmth_fit) / 2
