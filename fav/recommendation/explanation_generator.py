'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.models import Context


class ExplanationGenerator:
    """Builds a short natural-language justification for an outfit."""

    def explain(self, garments: list, context: Context, components: dict) -> str:
        """Explains why an outfit was suggested.

        Args:
            garments: Garments of the outfit.
            context: Interpreted request of the user.
            components: Score components of the outfit.

        Returns:
            A short explanation text.
        """
        names = ", ".join(f"{garment.color} {garment.garment_type}" for garment in garments)
        parts = [f"For a {context.occasion} occasion at {context.temperature:.0f}°C, "
                 f"this outfit combines: {names}."]
        if components["content"] >= 0.75:
            parts.append("Their warmth and formality match the situation.")
        if components["harmony"] >= 1.0:
            parts.append("The colours are balanced.")
        if components["personal"] > 0.1:
            parts.append("It resembles outfits you liked before.")
        if components["collaborative"] > 0.1:
            parts.append("Other users liked similar items.")
        return " ".join(parts)
