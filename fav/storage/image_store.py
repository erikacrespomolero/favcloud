'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import uuid
from abc import ABC, abstractmethod
from pathlib import Path

from PIL import Image

PLACEHOLDER_PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00"
                   b"\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7\x9a\xa0\xa0"
                   b"\x00\x00\x00\x00IEND\xaeB\x60\x82")


class ImageStore(ABC):
    """Common interface of the places where garment images are kept."""

    @abstractmethod
    def save(self, image: Image.Image) -> str:
        """Stores an image.

        Args:
            image: RGBA cutout of a garment.

        Returns:
            A reference that identifies the stored image.
        """

    @abstractmethod
    def load(self, reference: str) -> bytes:
        """Reads a stored image.

        Args:
            reference: Reference returned by save.

        Returns:
            The encoded image bytes.
        """

    @abstractmethod
    def delete(self, reference: str) -> None:
        """Removes a stored image.

        Args:
            reference: Reference returned by save.
        """


class FileImageStore(ImageStore):
    """Keeps the images as PNG files in a local folder."""

    def __init__(self, directory: Path):
        """Initializes the store.

        Args:
            directory: Folder where the PNG files are written.
        """
        self._directory = directory

    def save(self, image: Image.Image) -> str:
        """Writes the image to a new PNG file.

        Args:
            image: RGBA cutout of a garment.

        Returns:
            The path of the file.
        """
        self._directory.mkdir(parents=True, exist_ok=True)
        path = self._directory / f"{uuid.uuid4().hex}.png"
        image.save(path)
        return str(path)

    def load(self, reference: str) -> bytes:
        """Reads an image file.

        Args:
            reference: Path of the file.

        Returns:
            The file content, or a transparent pixel if the file is missing.
        """
        path = Path(reference)
        return path.read_bytes() if path.exists() else PLACEHOLDER_PNG

    def delete(self, reference: str) -> None:
        """Deletes an image file.

        Args:
            reference: Path of the file.
        """
        Path(reference).unlink(missing_ok=True)
