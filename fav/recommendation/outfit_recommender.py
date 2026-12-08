'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import itertools
import random

from fav.config import CATEGORIES, NEUTRAL_COLORS, Settings
from fav.learning.preference_learner import PreferenceLearner
from fav.models import Context, Outfit
from fav.recommendation.explanation_generator import ExplanationGenerator
from fav.recommendation.garment_scorer import GarmentScorer


class OutfitRecommender:
    """Hybrid recommender: content score + personal and collaborative preferences."""

    def __init__(self, scorer: GarmentScorer, learner: PreferenceLearner,
                 explainer: ExplanationGenerator, settings: Settings):
        """Initializes the recommender.

        Args:
            scorer: Content-based garment scorer.
            learner: Source of personal and collaborative preference scores.
            explainer: Generator of explanations.
            settings: Application settings.
        """
        self._scorer = scorer
        self._learner = learner
        self._explainer = explainer
        self._settings = settings

    def recommend(self, garments: list, context: Context, user_id: str) -> list:
        """Suggests the best outfits for a user and a context.

        Args:
            garments: Garments in the user's wardrobe.
            context: Interpreted request of the user.
            user_id: User requesting the outfits.

        Returns:
            A list of Outfit objects sorted by score, empty if no top and
            bottom are available.
        """
        groups = self._group_by_category(garments, context)
        if not groups:
            return []
        self._learner.refresh(user_id)
        outfits = [self._build_outfit(combination, context)
                   for combination in itertools.product(*groups)]
        outfits.sort(key=lambda outfit: outfit.score, reverse=True)
        selected = self._select_with_exploration(outfits)
        for outfit in selected:
            outfit.explanation = self._explainer.explain(
                outfit.garments, context, outfit.components)
        return selected

    def _group_by_category(self, garments: list, context: Context) -> list:
        """Groups garments by category, dropping outerwear in warm weather.

        Args:
            garments: Garments in the user's wardrobe.
            context: Interpreted request of the user.

        Returns:
            A list of garment lists, or an empty list if a top or bottom is missing.
        """
        by_category = {category: [] for category in CATEGORIES}
        for garment in garments:
            by_category[garment.category].append(garment)
        if not by_category["top"] or not by_category["bottom"]:
            return []
        if context.temperature >= self._settings.outerwear_threshold:
            by_category["outerwear"] = []
        return [group for group in by_category.values() if group]

    def _build_outfit(self, combination: tuple, context: Context) -> Outfit:
        """Scores one combination of garments.

        Args:
            combination: One garment per category.
            context: Interpreted request of the user.

        Returns:
            An Outfit with its total score and score components.
        """
        garments = list(combination)
        components = {
            "content": self._mean(self._scorer.score(garment, context) for garment in garments),
            "personal": self._mean(self._learner.personal_score(garment) for garment in garments),
            "collaborative": self._mean(
                self._learner.collaborative_score(garment) for garment in garments),
            "harmony": self._color_harmony(garments),
        }
        weights = self._settings.score_weights
        score = sum(weights[name] * value for name, value in components.items())
        return Outfit(garments=garments, score=score, components=components)

    def _color_harmony(self, garments: list) -> float:
        """Rewards outfits that use at most one non-neutral colour.

        Args:
            garments: Garments of the outfit.

        Returns:
            1.0, 0.5 or 0.0 depending on the number of non-neutral colours.
        """
        loud_colors = {garment.color for garment in garments} - NEUTRAL_COLORS
        return {0: 1.0, 1: 1.0, 2: 0.5}.get(len(loud_colors), 0.0)

    def _select_with_exploration(self, outfits: list) -> list:
        """Takes the best outfits, sometimes swapping the last one for a random one.

        Args:
            outfits: Outfits sorted from best to worst.

        Returns:
            The outfits to show to the user.
        """
        count = self._settings.suggestions_count
        selected, remaining = outfits[:count], outfits[count:]
        if remaining and random.random() < self._settings.exploration_rate:
            selected[-1] = random.choice(remaining)
        return selected

    @staticmethod
    def _mean(values) -> float:
        """Computes the average of an iterable of numbers.

        Args:
            values: Numbers to average.

        Returns:
            The arithmetic mean.
        """
        values = list(values)
        return sum(values) / len(values)
