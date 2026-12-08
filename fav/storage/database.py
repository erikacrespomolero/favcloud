'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import sqlite3
from abc import ABC, abstractmethod
from contextlib import closing
from pathlib import Path

from fav.storage.schema import SCHEMA


class Database(ABC):
    """Common interface of the storage backends (SQLite locally, PostgreSQL online).

    Queries use "?" as the placeholder for values.
    """

    @abstractmethod
    def execute(self, query: str, parameters: tuple = ()) -> None:
        """Runs a write query and commits it.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.
        """

    @abstractmethod
    def fetch_all(self, query: str, parameters: tuple = ()) -> list:
        """Runs a read query.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.

        Returns:
            A list of dictionaries, one per row.
        """


class SqliteDatabase(Database):
    """Local SQLite file that opens one short-lived connection per query."""

    def __init__(self, database_path: Path):
        """Creates the database file and its tables if they do not exist.

        Args:
            database_path: Location of the SQLite file.
        """
        self._database_path = database_path
        database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(database_path)) as connection:
            connection.executescript(SCHEMA)

    def execute(self, query: str, parameters: tuple = ()) -> None:
        """Runs a write query and commits it.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.
        """
        with closing(sqlite3.connect(self._database_path)) as connection:
            connection.execute(query, parameters)
            connection.commit()

    def fetch_all(self, query: str, parameters: tuple = ()) -> list:
        """Runs a read query.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.

        Returns:
            A list of dictionaries, one per row.
        """
        with closing(sqlite3.connect(self._database_path)) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(query, parameters).fetchall()
            return [dict(row) for row in rows]
