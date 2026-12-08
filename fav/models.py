'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from dataclasses import dataclass, field
from typing import Optional

from PIL import Image


@dataclass
class Detection:
    """A garment bounding box returned by the detector."""

    label: str
    confidence: float
    box: tuple  # (left, top, right, bottom) in pixels.


@dataclass
class ScanResult:
    """A detected garment with its isolated image and extracted attributes."""

    label: str
    category: str
    confidence: float
    cutout: Image.Image
    color: str
    pattern: str
    material: str
    warmth: int
    formality: int


@dataclass
class Garment:
    """A garment stored in the digital wardrobe."""

    user_id: str
    category: str
    garment_type: str
    color: str
    pattern: str
    material: str
    warmth: int
    formality: int
    image_path: str
    garment_id: Optional[int] = None

    def features(self) -> list:
        """Returns the feature keys used to learn user preferences.

        Returns:
            A list of strings such as "color:blue".
        """
        return [f"color:{self.color}", f"type:{self.garment_type}",
                f"pattern:{self.pattern}"]


@dataclass
class Context:
    """Interpreted situation for which an outfit is requested."""

    occasion: str
    temperature: float
    target_formality: int
    target_warmth: int


@dataclass
class Outfit:
    """A recommended combination of garments."""

    garments: list
    score: float
    components: dict = field(default_factory=dict)
    explanation: str = ""
