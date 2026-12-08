'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.models import Garment
from fav.storage.feedback_repository import PreferenceRepository


class PreferenceLearner:
    """Learns per-feature preferences from rewards (incremental bandit update)."""

    def __init__(self, repository: PreferenceRepository, learning_rate: float):
        """Initializes the learner.

        Args:
            repository: Storage of preference weights.
            learning_rate: Step size of each update, between 0 and 1.
        """
        self._repository = repository
        self._learning_rate = learning_rate
        self._personal_weights = {}
        self._collaborative_weights = {}

    def refresh(self, user_id: str) -> None:
        """Loads the weights needed to score garments for a user.

        Args:
            user_id: User for whom outfits will be scored.
        """
        self._personal_weights = self._repository.get_weights(user_id)
        self._collaborative_weights = self._repository.get_average_weights_of_others(user_id)

    def personal_score(self, garment: Garment) -> float:
        """Scores a garment using the user's own learned preferences.

        Args:
            garment: Garment to score.

        Returns:
            A value in [-1, 1].
        """
        return self._mean_weight(self._personal_weights, garment)

    def collaborative_score(self, garment: Garment) -> float:
        """Scores a garment using the preferences of other users.

        Args:
            garment: Garment to score.

        Returns:
            A value in [-1, 1].
        """
        return self._mean_weight(self._collaborative_weights, garment)

    def update(self, user_id: str, garment: Garment, reward: float) -> None:
        """Moves the weight of each garment feature towards the received reward.

        Args:
            user_id: User who gave the feedback.
            garment: Garment that received the reward.
            reward: Reward value in [-1, 1].
        """
        weights = self._repository.get_weights(user_id)
        for feature in garment.features():
            current_weight = weights.get(feature, 0.0)
            new_weight = current_weight + self._learning_rate * (reward - current_weight)
            self._repository.save_weight(user_id, feature, new_weight)

    @staticmethod
    def _mean_weight(weights: dict, garment: Garment) -> float:
        """Averages the weights of the features of a garment.

        Args:
            weights: Dictionary mapping feature keys to weights.
            garment: Garment whose features are looked up.

        Returns:
            The mean weight, with 0 for unknown features.
        """
        values = [weights.get(feature, 0.0) for feature in garment.features()]
        return sum(values) / len(values)
