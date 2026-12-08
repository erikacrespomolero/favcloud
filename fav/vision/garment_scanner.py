'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import logging
import time

from PIL import Image

from fav.config import CATEGORY_BY_LABEL
from fav.models import Detection, ScanResult
from fav.vision.background_remover import BackgroundRemover
from fav.vision.color_extractor import ColorExtractor
from fav.vision.garment_detector import GarmentDetector
from fav.vision.garment_profile import GarmentProfileSuggester
from fav.vision.material_classifier import MaterialClassifier
from fav.vision.pattern_estimator import PatternEstimator

logger = logging.getLogger("fav.scanner")


class GarmentScanner:
    """Runs the full digitalization pipeline on a photo."""

    def __init__(self, detector: GarmentDetector, background_remover: BackgroundRemover,
                 color_extractor: ColorExtractor, pattern_estimator: PatternEstimator,
                 material_classifier: MaterialClassifier,
                 profile_suggester: GarmentProfileSuggester, max_image_side: int = 1280):
        """Initializes the scanner with its pipeline stages.

        Args:
            detector: Finds garments and their bounding boxes.
            background_remover: Isolates each garment from the background.
            color_extractor: Obtains the main colour of each garment.
            pattern_estimator: Decides whether each garment is plain or patterned.
            material_classifier: Suggests the fabric of each garment.
            profile_suggester: Suggests initial warmth and formality values.
            max_image_side: Photos are shrunk so their longest side is at most this.
        """
        self._detector = detector
        self._background_remover = background_remover
        self._color_extractor = color_extractor
        self._pattern_estimator = pattern_estimator
        self._material_classifier = material_classifier
        self._profile_suggester = profile_suggester
        self._max_image_side = max_image_side

    def has_detector(self) -> bool:
        """Tells whether trained detector weights are available.

        Returns:
            True if garments can be detected automatically.
        """
        return self._detector.is_available()

    def scan(self, image: Image.Image) -> list:
        """Detects every garment in a photo and extracts its attributes.

        If nothing is detected, the whole image is treated as one garment.

        Args:
            image: Photo taken or uploaded by the user.

        Returns:
            A list of ScanResult objects.
        """
        image = self._shrink(image)
        started_at = time.perf_counter()
        detections = self._detector.detect(image)
        logger.info("Detected %d garments in %.1f s", len(detections),
                    time.perf_counter() - started_at)
        if not detections:
            detections = [Detection("unknown", 1.0, (0, 0, image.width, image.height))]
        return [self._analyze(image, detection) for detection in detections]

    def _analyze(self, image: Image.Image, detection: Detection) -> ScanResult:
        """Segments one detected garment and extracts its attributes.

        Args:
            image: Original photo.
            detection: Bounding box of the garment to analyze.

        Returns:
            A ScanResult with the cutout, colour, pattern and material.
        """
        started_at = time.perf_counter()
        cutout = self._background_remover.remove_background(image.crop(detection.box))
        logger.info("Background removed for '%s' in %.1f s", detection.label,
                    time.perf_counter() - started_at)
        category = CATEGORY_BY_LABEL.get(detection.label, "top")
        material = self._material_classifier.classify(cutout, detection.label, category)
        warmth, formality = self._profile_suggester.suggest(detection.label, category, material)
        return ScanResult(
            label=detection.label,
            category=category,
            confidence=detection.confidence,
            cutout=cutout,
            color=self._color_extractor.extract(cutout),
            pattern=self._pattern_estimator.estimate(cutout),
            material=material, warmth=warmth, formality=formality)

    def _shrink(self, image: Image.Image) -> Image.Image:
        """Reduces large photos, which speeds up every later stage.

        Args:
            image: Original photo.

        Returns:
            A copy whose longest side is at most max_image_side pixels.
        """
        resized = image.copy()
        resized.thumbnail((self._max_image_side, self._max_image_side))
        return resized
