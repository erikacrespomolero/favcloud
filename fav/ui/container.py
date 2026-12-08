'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import logging
from typing import Optional

from fav.config import COLOR_PALETTE, MATERIAL_DESCRIPTIONS, MATERIAL_PRIORS, Settings
from fav.accounts.auth_service import AuthService, PasswordHasher
from fav.learning.feedback_service import FeedbackService
from fav.learning.preference_learner import PreferenceLearner
from fav.recommendation.context_parser import ContextParser
from fav.recommendation.explanation_generator import ExplanationGenerator
from fav.recommendation.garment_scorer import GarmentScorer
from fav.recommendation.outfit_recommender import OutfitRecommender
from fav.recommendation.weather_service import WeatherService
from fav.storage.storage_factory import StorageFactory
from fav.storage.feedback_repository import FeedbackRepository, PreferenceRepository
from fav.storage.user_repository import UserRepository
from fav.storage.wardrobe_repository import WardrobeRepository
from fav.ui.styler import PageStyler
from fav.vision.background_remover import BackgroundRemover
from fav.vision.color_extractor import ColorExtractor
from fav.vision.garment_detector import GarmentDetector
from fav.vision.garment_profile import GarmentProfileSuggester
from fav.vision.garment_scanner import GarmentScanner
from fav.vision.material_classifier import MaterialClassifier
from fav.vision.pattern_estimator import PatternEstimator


class ServiceContainer:
    """Builds every service once and exposes them to the user interface."""

    def __init__(self, settings: Optional[Settings] = None):
        """Creates and wires all the application services.

        Args:
            settings: Application settings; the defaults are used if omitted.
        """
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
        self.settings = settings or Settings()
        database = StorageFactory.create_database(self.settings)
        self.images = StorageFactory.create_image_store(self.settings, database)
        self.wardrobe = WardrobeRepository(database)
        self.auth = AuthService(UserRepository(database), PasswordHasher(),
                                self.settings.invite_code)
        self.styler = PageStyler(self.settings.assets_directory)
        self.feedback_repository = FeedbackRepository(database)
        learner = PreferenceLearner(PreferenceRepository(database),
                                    self.settings.learning_rate)
        self.scanner = GarmentScanner(
            GarmentDetector(self.settings.detector_weights,
                            self.settings.detection_confidence,
                            self.settings.max_detections),
            BackgroundRemover(self.settings.background_model),
            ColorExtractor(COLOR_PALETTE),
            PatternEstimator(),
            MaterialClassifier(MATERIAL_DESCRIPTIONS, MATERIAL_PRIORS, self.settings.material_model),
            GarmentProfileSuggester(),
            self.settings.max_image_side)
        self.weather = WeatherService(self.settings)
        self.context_parser = ContextParser()
        self.recommender = OutfitRecommender(
            GarmentScorer(), learner, ExplanationGenerator(), self.settings)
        self.feedback = FeedbackService(self.feedback_repository, learner)
