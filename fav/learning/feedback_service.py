'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from fav.learning.preference_learner import PreferenceLearner
from fav.models import Context, Outfit
from fav.storage.feedback_repository import FeedbackRepository


class FeedbackService:
    """Registers user feedback and converts it into learning rewards."""

    REWARD_ACCEPT = 1.0
    REWARD_REJECT = -1.0
    REWARD_KEPT = 0.5
    REWARD_REMOVED = -0.5
    REWARD_ADDED = 1.0

    def __init__(self, repository: FeedbackRepository, learner: PreferenceLearner):
        """Initializes the service.

        Args:
            repository: Storage of interactions.
            learner: Learner updated with every feedback event.
        """
        self._repository = repository
        self._learner = learner

    def accept(self, user_id: str, outfit: Outfit, context: Context) -> None:
        """Registers that the user accepted an outfit.

        Args:
            user_id: User who gave the feedback.
            outfit: Accepted outfit.
            context: Context of the request.
        """
        rewards = [(garment, self.REWARD_ACCEPT) for garment in outfit.garments]
        self._register(user_id, "accept", outfit.garments, context, rewards)

    def reject(self, user_id: str, outfit: Outfit, context: Context) -> None:
        """Registers that the user rejected an outfit.

        Args:
            user_id: User who gave the feedback.
            outfit: Rejected outfit.
            context: Context of the request.
        """
        rewards = [(garment, self.REWARD_REJECT) for garment in outfit.garments]
        self._register(user_id, "reject", outfit.garments, context, rewards)

    def modify(self, user_id: str, outfit: Outfit, final_garments: list,
               context: Context) -> None:
        """Registers that the user changed some garments of an outfit.

        Args:
            user_id: User who gave the feedback.
            outfit: Suggested outfit.
            final_garments: Garments the user finally chose.
            context: Context of the request.
        """
        original_ids = {garment.garment_id for garment in outfit.garments}
        final_ids = {garment.garment_id for garment in final_garments}
        rewards = [(garment, self.REWARD_KEPT if garment.garment_id in final_ids
                    else self.REWARD_REMOVED) for garment in outfit.garments]
        rewards += [(garment, self.REWARD_ADDED) for garment in final_garments
                    if garment.garment_id not in original_ids]
        self._register(user_id, "modify", final_garments, context, rewards)

    def _register(self, user_id: str, action: str, final_garments: list,
                  context: Context, rewards: list) -> None:
        """Stores the interaction and updates the learner.

        Args:
            user_id: User who gave the feedback.
            action: One of "accept", "modify" or "reject".
            final_garments: Garments of the final outfit.
            context: Context of the request.
            rewards: List of (garment, reward) pairs.
        """
        mean_reward = sum(reward for garment, reward in rewards) / len(rewards)
        garment_ids = [garment.garment_id for garment in final_garments]
        self._repository.log(user_id, garment_ids, context.occasion,
                             context.temperature, action, mean_reward)
        for garment, reward in rewards:
            self._learner.update(user_id, garment, reward)
