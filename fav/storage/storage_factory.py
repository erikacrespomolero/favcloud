'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.config import Settings
from fav.storage.database import Database, SqliteDatabase
from fav.storage.database_image_store import DatabaseImageStore
from fav.storage.image_store import FileImageStore, ImageStore


class StorageFactory:
    """Chooses the storage backends: local files or an online PostgreSQL database."""

    @staticmethod
    def create_database(settings: Settings) -> Database:
        """Builds the database selected by the settings.

        Args:
            settings: Application settings.

        Returns:
            A PostgreSQL database if a URL is configured, otherwise a local SQLite file.
        """
        if settings.database_url:
            from fav.storage.postgres_database import PostgresDatabase  # Only needed online.
            return PostgresDatabase(settings.database_url)
        return SqliteDatabase(settings.database_path)

    @staticmethod
    def create_image_store(settings: Settings, database: Database) -> ImageStore:
        """Builds the image store selected by the settings.

        Args:
            settings: Application settings.
            database: Database already created by create_database.

        Returns:
            An image store inside the database if a URL is configured, otherwise local files.
        """
        if settings.database_url:
            return DatabaseImageStore(database)
        return FileImageStore(settings.images_directory)
