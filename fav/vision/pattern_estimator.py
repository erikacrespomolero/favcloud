'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import cv2
import numpy as np
from PIL import Image


class PatternEstimator:
    """Classifies a garment as plain or patterned from its edge density."""

    def __init__(self, edge_threshold: float = 0.08):
        """Initializes the estimator.

        Args:
            edge_threshold: Edge density above which a garment is patterned.
        """
        self._edge_threshold = edge_threshold

    def estimate(self, cutout: Image.Image) -> str:
        """Estimates the pattern of a garment.

        Args:
            cutout: RGBA image whose transparent pixels are the background.

        Returns:
            "plain" or "patterned".
        """
        rgba = np.array(cutout.convert("RGBA"))
        mask = (rgba[:, :, 3] > 128).astype(np.uint8)
        inner_mask = cv2.erode(mask, np.ones((7, 7), np.uint8)) > 0
        if inner_mask.sum() == 0:
            return "plain"
        gray = cv2.cvtColor(np.ascontiguousarray(rgba[:, :, :3]), cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 80, 160) > 0
        edge_density = edges[inner_mask].sum() / inner_mask.sum()
        return "patterned" if edge_density > self._edge_threshold else "plain"
