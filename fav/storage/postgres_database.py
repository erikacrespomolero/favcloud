'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from contextlib import contextmanager

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

from fav.storage.database import Database
from fav.storage.schema import SCHEMA


class PostgresDatabase(Database):
    """PostgreSQL backend (for example Neon) that reuses connections from a pool.

    Serverless databases close idle connections, so a query that fails because
    of a dead connection is repeated once on a fresh one.
    """

    def __init__(self, database_url: str):
        """Connects to the database and creates the tables if they do not exist.

        Args:
            database_url: Connection URL, for example postgresql://user:password@host/db.
        """
        self._pool = pool.ThreadedConnectionPool(1, 5, dsn=database_url)
        self._run(self._translate_schema(SCHEMA), (), fetch=False)

    def execute(self, query: str, parameters: tuple = ()) -> None:
        """Runs a write query and commits it.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.
        """
        self._run(query, parameters, fetch=False)

    def fetch_all(self, query: str, parameters: tuple = ()) -> list:
        """Runs a read query.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.

        Returns:
            A list of dictionaries, one per row.
        """
        return self._run(query, parameters, fetch=True)

    def _run(self, query: str, parameters: tuple, fetch: bool):
        """Runs a query, retrying once if the pooled connection was dead.

        Args:
            query: SQL statement with "?" placeholders.
            parameters: Values for the placeholders.
            fetch: True to return the resulting rows.

        Returns:
            A list of dictionaries if fetch is True, otherwise None.
        """
        for attempt in range(2):
            try:
                with self._connection() as connection:
                    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                        cursor.execute(query.replace("?", "%s"), parameters)
                        return [dict(row) for row in cursor.fetchall()] if fetch else None
            except (psycopg2.OperationalError, psycopg2.InterfaceError):
                if attempt == 1:
                    raise

    @contextmanager
    def _connection(self):
        """Lends a pooled connection, committing on success and discarding it if it broke."""
        connection = self._pool.getconn()
        broken = False
        try:
            yield connection
            connection.commit()
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            broken = True
            raise
        except Exception:
            connection.rollback()
            raise
        finally:
            self._pool.putconn(connection, close=broken)

    @staticmethod
    def _translate_schema(schema: str) -> str:
        """Converts the SQLite schema into PostgreSQL syntax.

        Args:
            schema: Schema written in SQLite syntax.

        Returns:
            The equivalent PostgreSQL schema.
        """
        return (schema.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
                .replace(" REAL", " DOUBLE PRECISION").replace("BLOB", "BYTEA"))
