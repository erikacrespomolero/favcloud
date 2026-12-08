'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CATEGORIES = ("top", "bottom", "outerwear", "shoes")
MATERIALS = ("cotton", "denim", "wool", "leather", "synthetic", "linen", "unknown")
STYLES = ("relaxed", "balanced", "elegant")

# Text used by CLIP to describe each material, and how common each material is
# for each garment category (common-sense assumptions, not measured data).
MATERIAL_DESCRIPTIONS = {
    "cotton": "soft cotton fabric", "denim": "blue denim jeans fabric",
    "wool": "knitted wool", "leather": "leather", "synthetic": "shiny polyester fabric",
    "linen": "wrinkled linen fabric",
}
MATERIAL_PRIORS = {
    "top": {"cotton": 0.45, "denim": 0.05, "wool": 0.15, "leather": 0.03, "synthetic": 0.22, "linen": 0.10},
    "bottom": {"cotton": 0.25, "denim": 0.45, "wool": 0.08, "leather": 0.04, "synthetic": 0.12, "linen": 0.06},
    "outerwear": {"cotton": 0.15, "denim": 0.10, "wool": 0.30, "leather": 0.15, "synthetic": 0.25, "linen": 0.05},
    "shoes": {"cotton": 0.15, "denim": 0.05, "wool": 0.05, "leather": 0.40, "synthetic": 0.30, "linen": 0.05},
}

COLOR_PALETTE = {
    "black": (20, 20, 20), "white": (240, 240, 240), "gray": (128, 128, 128),
    "beige": (222, 200, 160), "brown": (110, 70, 40), "red": (200, 30, 40),
    "orange": (240, 130, 30), "yellow": (240, 220, 50), "green": (40, 150, 70),
    "blue": (40, 90, 200), "navy": (20, 30, 90), "purple": (130, 60, 160),
    "pink": (240, 150, 190), "dark gray": (64, 64, 64), "light blue": (150, 180, 220),
    "olive": (100, 115, 55), "dark green": (25, 85, 45),
}
NEUTRAL_COLORS = frozenset({"black", "white", "gray", "dark gray", "beige", "brown", "navy", "unknown"})

# Maps detector labels (generic and DeepFashion2 names) to wardrobe categories.
CATEGORY_BY_LABEL = {
    "shirt": "top", "t-shirt": "top", "top": "top", "blouse": "top", "sweater": "top",
    "hoodie": "top", "vest": "top", "sling": "top", "short sleeve top": "top",
    "long sleeve top": "top", "pants": "bottom", "jeans": "bottom", "shorts": "bottom",
    "skirt": "bottom", "trousers": "bottom", "jacket": "outerwear", "coat": "outerwear",
    "short sleeve outwear": "outerwear", "long sleeve outwear": "outerwear",
    "shoe": "shoes", "shoes": "shoes", "sneakers": "shoes", "boots": "shoes",
}

OCCASION_FORMALITY = {"sport": 1, "casual": 2, "party": 3, "work": 4, "formal": 5}
OCCASION_KEYWORDS = {
    "sport": ("gym", "run", "sport", "workout", "hike"),
    "formal": ("wedding", "ceremony", "gala", "formal"),
    "work": ("work", "office", "interview", "meeting"),
    "party": ("party", "date", "dinner", "club"),
    "casual": ("casual", "walk", "coffee", "shopping", "friends"),
}
STYLE_OFFSET = {"relaxed": -1, "balanced": 0, "elegant": 1}
WARMTH_BY_TEMPERATURE = ((26, 1), (21, 2), (16, 3), (10, 4))


@dataclass(frozen=True)
class Settings:
    """Application-wide configuration values."""

    database_path: Path = PROJECT_ROOT / "data" / "wardrobe.db"
    images_directory: Path = PROJECT_ROOT / "data" / "images"
    assets_directory: Path = PROJECT_ROOT / "assets"
    database_url: Optional[str] = None  # PostgreSQL URL; empty means local SQLite and files.
    invite_code: Optional[str] = None  # If set, creating an account requires it.
    detector_weights: Path = PROJECT_ROOT / "models" / "clothing_detector.pt"
    background_model: str = "isnet-general-use"  # Faster alternative: "u2netp".
    material_model: Optional[str] = "openai/clip-vit-base-patch32"  # None disables it.
    max_image_side: int = 1280
    max_detections: int = 6
    detection_confidence: float = 0.4
    latitude: float = 28.4874
    longitude: float = -16.3141
    weather_cache_seconds: int = 600
    weather_timeout_seconds: int = 3
    fallback_temperature: float = 18.0
    outerwear_threshold: float = 16.0
    exploration_rate: float = 0.1
    learning_rate: float = 0.3
    suggestions_count: int = 3
    score_weights: dict = field(default_factory=lambda: {
        "content": 0.5, "personal": 0.2, "collaborative": 0.1, "harmony": 0.2})

    @classmethod
    def from_mappings(cls, *mappings: Mapping) -> "Settings":
        """Builds the settings, letting FAV_* values override the defaults.

        Args:
            *mappings: Mappings such as os.environ or the Streamlit secrets;
                later ones win over earlier ones.

        Returns:
            The resulting Settings. FAV_MATERIAL_MODEL set to "none" disables CLIP.
        """
        values = {}
        for mapping in mappings:
            values.update(mapping)
        names = {"FAV_DATABASE_URL": "database_url", "FAV_INVITE_CODE": "invite_code",
                 "FAV_BACKGROUND_MODEL": "background_model"}
        overrides = {field_name: str(values[key]).strip()
                     for key, field_name in names.items() if str(values.get(key, "")).strip()}
        if "FAV_MATERIAL_MODEL" in values:
            model_name = str(values["FAV_MATERIAL_MODEL"]).strip()
            overrides["material_model"] = None if model_name.lower() in ("", "none") else model_name
        return cls(**overrides)
