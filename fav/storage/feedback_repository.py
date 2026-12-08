'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.storage.database import Database


class FeedbackRepository:
    """Stores the interactions of users with suggested outfits."""

    def __init__(self, database: Database):
        """Initializes the repository.

        Args:
            database: Database used for persistence.
        """
        self._database = database

    def log(self, user_id: str, garment_ids: list, occasion: str, temperature: float,
            action: str, reward: float) -> None:
        """Records one feedback event, which also acts as the outfit history.

        Args:
            user_id: User who gave the feedback.
            garment_ids: Ids of the garments of the final outfit.
            occasion: Occasion of the request.
            temperature: Temperature used for the request.
            action: One of "accept", "modify" or "reject".
            reward: Reward value derived from the action.
        """
        self._database.execute(
            "INSERT INTO interactions (user_id, garment_ids, occasion, temperature,"
            " action, reward) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, ",".join(str(garment_id) for garment_id in garment_ids),
             occasion, temperature, action, reward))

    def count_by_action(self, user_id: str) -> dict:
        """Counts the feedback events of a user grouped by action.

        Args:
            user_id: User whose events are counted.

        Returns:
            A dictionary such as {"accept": 4, "reject": 1}.
        """
        rows = self._database.fetch_all(
            "SELECT action, COUNT(*) AS total FROM interactions WHERE user_id = ?"
            " GROUP BY action", (user_id,))
        return {row["action"]: row["total"] for row in rows}


class PreferenceRepository:
    """Stores the learned preference weight of each garment feature per user."""

    def __init__(self, database: Database):
        """Initializes the repository.

        Args:
            database: Database used for persistence.
        """
        self._database = database

    def get_weights(self, user_id: str) -> dict:
        """Returns the preference weights of one user.

        Args:
            user_id: User whose weights are requested.

        Returns:
            A dictionary mapping feature keys to weights in [-1, 1].
        """
        rows = self._database.fetch_all(
            "SELECT feature, weight FROM preferences WHERE user_id = ?", (user_id,))
        return {row["feature"]: row["weight"] for row in rows}

    def get_average_weights_of_others(self, user_id: str) -> dict:
        """Returns the average weight of each feature across the other users.

        Args:
            user_id: User to exclude from the average.

        Returns:
            A dictionary mapping feature keys to average weights.
        """
        rows = self._database.fetch_all(
            "SELECT feature, AVG(weight) AS weight FROM preferences"
            " WHERE user_id != ? GROUP BY feature", (user_id,))
        return {row["feature"]: row["weight"] for row in rows}

    def save_weight(self, user_id: str, feature: str, weight: float) -> None:
        """Inserts or updates the weight of a feature.

        Args:
            user_id: Owner of the preference.
            feature: Feature key such as "color:blue".
            weight: New weight value.
        """
        self._database.execute(
            "INSERT INTO preferences (user_id, feature, weight) VALUES (?, ?, ?)"
            " ON CONFLICT(user_id, feature) DO UPDATE SET weight = excluded.weight",
            (user_id, feature, weight))
