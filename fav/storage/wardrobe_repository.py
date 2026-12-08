'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.models import Garment
from fav.storage.database import Database


class WardrobeRepository:
    """Persists and retrieves the garments of each user."""

    def __init__(self, database: Database):
        """Initializes the repository.

        Args:
            database: Database used for persistence.
        """
        self._database = database

    def add(self, garment: Garment) -> None:
        """Stores a new garment.

        Args:
            garment: Garment to store.
        """
        self._database.execute(
            "INSERT INTO garments (user_id, category, garment_type, color, pattern,"
            " material, warmth, formality, image_path) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (garment.user_id, garment.category, garment.garment_type, garment.color,
             garment.pattern, garment.material, garment.warmth, garment.formality,
             garment.image_path))

    def list_by_user(self, user_id: str) -> list:
        """Lists every garment owned by a user.

        Args:
            user_id: Owner of the wardrobe.

        Returns:
            A list of Garment objects.
        """
        rows = self._database.fetch_all(
            "SELECT * FROM garments WHERE user_id = ? ORDER BY garment_id", (user_id,))
        return [Garment(**row) for row in rows]

    def delete(self, garment_id: int) -> None:
        """Removes a garment from the wardrobe.

        Args:
            garment_id: Id of the garment to remove.
        """
        self._database.execute("DELETE FROM garments WHERE garment_id = ?", (garment_id,))
