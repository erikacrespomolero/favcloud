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
from sklearn.cluster import KMeans


class ColorExtractor:
    """Finds the dominant colour of a garment and maps it to a colour name.

    Only the central part of the cutout is used, because the edges often contain
    shadows, skin or shoes that would distort the result.
    """

    def __init__(self, palette: dict, sample_size: int = 2000, cluster_count: int = 3,
                 central_fraction: float = 0.5):
        """Initializes the extractor.

        Args:
            palette: Dictionary mapping colour names to RGB tuples.
            sample_size: Maximum number of garment pixels used for clustering.
            cluster_count: Number of colour clusters searched with K-means.
            central_fraction: Fraction of the width and height that is analyzed.
        """
        self._names = list(palette.keys())
        self._colors_lab = self._to_lab(np.array(list(palette.values())))
        self._sample_size = sample_size
        self._cluster_count = cluster_count
        self._central_fraction = central_fraction

    def extract(self, cutout: Image.Image) -> str:
        """Returns the name of the main colour of a garment.

        Args:
            cutout: RGBA image whose transparent pixels are the background.

        Returns:
            A colour name from the palette, or "unknown" if there are too few pixels.
        """
        central = self._central_region(np.array(cutout.convert("RGBA")))
        pixels = central.reshape(-1, 4)
        foreground = pixels[pixels[:, 3] > 128][:, :3]
        if len(foreground) < self._cluster_count:
            return "unknown"
        if len(foreground) > self._sample_size:
            chosen = np.random.default_rng(0).choice(
                len(foreground), self._sample_size, replace=False)
            foreground = foreground[chosen]
        clustering = KMeans(n_clusters=self._cluster_count, n_init=3, random_state=0)
        clustering.fit(foreground)
        largest_cluster = np.bincount(clustering.labels_).argmax()
        return self._nearest_name(clustering.cluster_centers_[largest_cluster])

    def _central_region(self, rgba: np.ndarray) -> np.ndarray:
        """Crops the central part of an image array.

        Args:
            rgba: Array with shape (height, width, 4).

        Returns:
            The central region of the array.
        """
        height, width = rgba.shape[:2]
        margin_y = int(height * (1 - self._central_fraction) / 2)
        margin_x = int(width * (1 - self._central_fraction) / 2)
        return rgba[margin_y:height - margin_y, margin_x:width - margin_x]

    def _nearest_name(self, rgb_color: np.ndarray) -> str:
        """Finds the palette colour closest to an RGB value.

        Args:
            rgb_color: Array with the red, green and blue values.

        Returns:
            The name of the closest palette colour.
        """
        distances = np.linalg.norm(self._colors_lab - self._to_lab(rgb_color)[0], axis=1)
        return self._names[int(distances.argmin())]

    @staticmethod
    def _to_lab(rgb_values: np.ndarray) -> np.ndarray:
        """Converts RGB colours to the CIE Lab space, where distances match perception.

        Args:
            rgb_values: Array of RGB colours (0-255) with shape (n, 3) or (3,).

        Returns:
            An array with shape (n, 3) with the Lab values.
        """
        normalized = (np.asarray(rgb_values, dtype=np.float32) / 255).reshape(-1, 1, 3)
        return cv2.cvtColor(normalized, cv2.COLOR_RGB2Lab).reshape(-1, 3)
