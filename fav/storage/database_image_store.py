'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import threading
import uuid
from collections import OrderedDict
from io import BytesIO

from PIL import Image

from fav.storage.database import Database
from fav.storage.image_store import PLACEHOLDER_PNG, ImageStore


class DatabaseImageStore(ImageStore):
    """Keeps the images inside the database, so they survive server restarts.

    Images are shrunk and stored as WebP to save space, and recently used ones
    are kept in memory to avoid downloading them again on every page refresh.
    """

    MAX_SIDE = 640
    CACHE_SIZE = 200

    def __init__(self, database: Database):
        """Initializes the store.

        Args:
            database: Database that holds the images table.
        """
        self._database = database
        self._cache = OrderedDict()
        self._lock = threading.Lock()

    def save(self, image: Image.Image) -> str:
        """Stores an image in the database.

        Args:
            image: RGBA cutout of a garment.

        Returns:
            The key of the stored image.
        """
        smaller = image.copy()
        smaller.thumbnail((self.MAX_SIDE, self.MAX_SIDE))
        buffer = BytesIO()
        smaller.save(buffer, format="WEBP", quality=85)
        key = f"db-{uuid.uuid4().hex}"
        self._database.execute("INSERT INTO images (image_key, image_data) VALUES (?, ?)",
                               (key, buffer.getvalue()))
        return key

    def load(self, reference: str) -> bytes:
        """Reads an image, using the memory cache when possible.

        Args:
            reference: Key returned by save.

        Returns:
            The encoded image, or a transparent pixel if it does not exist.
        """
        with self._lock:
            if reference in self._cache:
                self._cache.move_to_end(reference)
                return self._cache[reference]
        rows = self._database.fetch_all(
            "SELECT image_data FROM images WHERE image_key = ?", (reference,))
        if not rows:
            return PLACEHOLDER_PNG
        data = bytes(rows[0]["image_data"])
        with self._lock:
            self._cache[reference] = data
            while len(self._cache) > self.CACHE_SIZE:
                self._cache.popitem(last=False)
        return data

    def delete(self, reference: str) -> None:
        """Removes an image from the database and the cache.

        Args:
            reference: Key returned by save.
        """
        self._database.execute("DELETE FROM images WHERE image_key = ?", (reference,))
        with self._lock:
            self._cache.pop(reference, None)
