'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from typing import Optional

from fav.storage.database import Database


class UserRepository:
    """Stores user accounts (only password hashes, never passwords)."""

    def __init__(self, database: Database):
        """Initializes the repository.

        Args:
            database: Database used for persistence.
        """
        self._database = database

    def add(self, username: str, password_salt: str, password_hash: str) -> None:
        """Stores a new account.

        Args:
            username: Unique, already normalized user name.
            password_salt: Random salt used to hash the password, as hex text.
            password_hash: Password hash, as hex text.
        """
        self._database.execute(
            "INSERT INTO users (username, password_salt, password_hash) VALUES (?, ?, ?)",
            (username, password_salt, password_hash))

    def get(self, username: str) -> Optional[dict]:
        """Looks up an account.

        Args:
            username: Normalized user name.

        Returns:
            A dictionary with the stored columns, or None if it does not exist.
        """
        rows = self._database.fetch_all("SELECT * FROM users WHERE username = ?", (username,))
        return rows[0] if rows else None
