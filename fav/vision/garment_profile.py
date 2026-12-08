'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

# (warmth, formality) from 1 to 5 for each detector label (DeepFashion2 names).
PROFILE_BY_LABEL = {
    "short sleeve top": (1, 2), "long sleeve top": (2, 3), "sling": (1, 2),
    "vest": (2, 3), "short sleeve outwear": (3, 3), "long sleeve outwear": (4, 4),
    "shorts": (1, 1), "trousers": (3, 3), "skirt": (2, 3),
}
PROFILE_BY_CATEGORY = {"top": (2, 2), "bottom": (3, 3), "outerwear": (4, 4), "shoes": (3, 3)}
WARMTH_OFFSET = {"wool": 1, "leather": 1, "linen": -1}
FORMALITY_OFFSET = {"leather": 1, "wool": 1, "denim": -1, "synthetic": -1}


class GarmentProfileSuggester:
    """Suggests initial warmth and formality values for a scanned garment."""

    def suggest(self, label: str, category: str, material: str) -> tuple:
        """Estimates how warm and how formal a garment is.

        The base values come from the garment type and are then adjusted by
        its material (wool is warmer, denim less formal, and so on).

        Args:
            label: Detector label of the garment.
            category: Wardrobe category of the garment.
            material: Suggested material name.

        Returns:
            A (warmth, formality) tuple with values between 1 and 5.
        """
        base = PROFILE_BY_LABEL.get(label) or PROFILE_BY_CATEGORY.get(category, (3, 3))
        warmth = base[0] + WARMTH_OFFSET.get(material, 0)
        formality = base[1] + FORMALITY_OFFSET.get(material, 0)
        return max(1, min(5, warmth)), max(1, min(5, formality))
