'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import json
from pathlib import Path

from PIL import Image

CATEGORY_NAMES = {
    1: "short sleeve top", 2: "long sleeve top", 3: "short sleeve outwear",
    4: "long sleeve outwear", 5: "vest", 6: "sling", 7: "shorts", 8: "trousers",
    9: "skirt", 10: "short sleeve dress", 11: "long sleeve dress", 12: "vest dress",
    13: "sling dress",
}
DRESS_CATEGORY_IDS = frozenset({10, 11, 12, 13})


class DeepFashion2LabelBuilder:
    """Translates DeepFashion2 annotations into YOLO label lines."""

    def __init__(self, excluded_category_ids: frozenset = DRESS_CATEGORY_IDS):
        """Initializes the builder.

        Args:
            excluded_category_ids: DeepFashion2 category ids to ignore.
        """
        kept_ids = [category_id for category_id in CATEGORY_NAMES
                    if category_id not in excluded_category_ids]
        self._class_index = {category_id: index for index, category_id in enumerate(kept_ids)}

    def class_names(self) -> dict:
        """Returns the names of the kept classes.

        Returns:
            A dictionary mapping YOLO class indices to category names.
        """
        return {index: CATEGORY_NAMES[category_id]
                for category_id, index in self._class_index.items()}

    def build_lines(self, annotation_path: Path, image_path: Path) -> list:
        """Builds the YOLO label lines of an image.

        Args:
            annotation_path: DeepFashion2 JSON file of the image.
            image_path: Image file, read to obtain its size.

        Returns:
            One "class x_center y_center width height" string per kept garment.
        """
        with Image.open(image_path) as image:
            width, height = image.size
        annotation = json.loads(annotation_path.read_text())
        items = [value for key, value in annotation.items() if key.startswith("item")]
        return [self._format_line(item, width, height) for item in items
                if item["category_id"] in self._class_index]

    def _format_line(self, item: dict, width: int, height: int) -> str:
        """Converts a DeepFashion2 box (x1, y1, x2, y2) to normalized YOLO values.

        Args:
            item: DeepFashion2 garment annotation.
            width: Image width in pixels.
            height: Image height in pixels.

        Returns:
            The YOLO label line of the garment.
        """
        left, top, right, bottom = item["bounding_box"]
        left, right = max(left, 0), min(right, width)
        top, bottom = max(top, 0), min(bottom, height)
        values = ((left + right) / 2 / width, (top + bottom) / 2 / height,
                  (right - left) / width, (bottom - top) / height)
        class_index = self._class_index[item["category_id"]]
        return f"{class_index} " + " ".join(f"{value:.6f}" for value in values)
