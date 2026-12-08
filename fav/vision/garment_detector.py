'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import logging
from pathlib import Path

from PIL import Image

from fav.models import Detection

logger = logging.getLogger("fav.detector")


class GarmentDetector:
    """Detects garments in an image using a fine-tuned YOLOv8 model."""

    def __init__(self, weights_path: Path, confidence: float, max_detections: int = 6):
        """Initializes the detector without loading the model yet.

        Args:
            weights_path: Path to the fine-tuned YOLOv8 weights (.pt file).
            confidence: Minimum confidence for a detection to be kept.
            max_detections: Maximum number of garments returned per image.
        """
        self._weights_path = weights_path
        self._confidence = confidence
        self._max_detections = max_detections
        self._model = None

    def is_available(self) -> bool:
        """Tells whether the trained weights file exists.

        Returns:
            True if the detector can be used.
        """
        return self._weights_path.exists()

    def detect(self, image: Image.Image) -> list:
        """Finds the garments present in an image.

        Args:
            image: Photo of one or several garments.

        Returns:
            A list of Detection objects, empty if no weights are available.
        """
        if not self.is_available():
            return []
        result = self._load_model().predict(
            source=image, conf=self._confidence, max_det=self._max_detections,
            agnostic_nms=True, verbose=False)[0]
        boxes = result.boxes.xyxy.tolist()
        class_ids = result.boxes.cls.tolist()
        confidences = result.boxes.conf.tolist()
        return [
            Detection(label=result.names[int(class_id)], confidence=confidence,
                      box=tuple(int(coordinate) for coordinate in box))
            for box, class_id, confidence in zip(boxes, class_ids, confidences)
        ]

    def _load_model(self) -> object:
        """Loads the YOLO model the first time it is needed.

        Returns:
            The loaded YOLO model.
        """
        if self._model is None:
            from ultralytics import YOLO  # Heavy import, only needed when scanning.
            self._model = YOLO(str(self._weights_path))
            logger.info("Detector classes: %s", list(self._model.names.values()))
        return self._model
