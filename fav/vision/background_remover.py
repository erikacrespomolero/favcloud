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


class BackgroundRemover:
    """Isolates a garment from its background and cleans the resulting mask."""

    def __init__(self, model_name: str):
        """Initializes the remover without loading the model yet.

        Args:
            model_name: rembg model name, for example "silueta".
        """
        self._model_name = model_name
        self._session = None

    def remove_background(self, image: Image.Image) -> Image.Image:
        """Removes the background of an image.

        Args:
            image: Crop that contains a single garment.

        Returns:
            An RGBA image with a solid garment and a transparent background.
        """
        from rembg import remove  # Heavy import, only needed when scanning.
        if self._session is None:
            self._session = self._create_session()
        cutout = remove(image.convert("RGB"), session=self._session, post_process_mask=True)
        mask = self._clean_mask(np.array(cutout.getchannel("A")))
        cutout.putalpha(Image.fromarray(mask))
        return cutout

    def _clean_mask(self, alpha: np.ndarray) -> np.ndarray:
        """Makes the garment fully opaque and its edge slightly soft.

        Semi-transparent areas inside the garment are what make cutouts look
        dark or washed out, so the mask is binarized and its holes are filled.

        Args:
            alpha: Alpha channel returned by the segmentation model.

        Returns:
            The cleaned alpha channel.
        """
        solid = self._fill_holes((alpha > 127).astype(np.uint8) * 255)
        solid = cv2.erode(solid, np.ones((3, 3), np.uint8))
        return cv2.GaussianBlur(solid, (5, 5), 0)

    @staticmethod
    def _fill_holes(mask: np.ndarray) -> np.ndarray:
        """Fills the background areas that are enclosed by the garment.

        Args:
            mask: Binary mask with values 0 and 255.

        Returns:
            The mask without internal holes.
        """
        padded = cv2.copyMakeBorder(mask, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
        flooded = padded.copy()
        cv2.floodFill(flooded, None, (0, 0), 255)
        return (padded | cv2.bitwise_not(flooded))[1:-1, 1:-1]

    def _create_session(self):
        """Creates the rembg session with a memory-friendly onnxruntime configuration.

        Disabling the CPU memory arena keeps the results identical but lowers the
        peak memory a lot (about 1.8 GB to 0.6 GB with isnet-general-use).

        Returns:
            The rembg session.
        """
        import onnxruntime
        from rembg import new_session
        options = onnxruntime.SessionOptions()
        options.enable_cpu_mem_arena = False
        options.enable_mem_pattern = False
        try:
            return new_session(self._model_name, sess_opts=options)
        except TypeError:
            return new_session(self._model_name)  # Older rembg versions take no session options.
