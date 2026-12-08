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

from PIL import Image

logger = logging.getLogger("fav.material")


class MaterialClassifier:
    """Suggests the fabric of a garment with zero-shot CLIP and common-sense priors.

    CLIP compares the garment image with prompts such as "a close-up photo of
    trousers made of blue denim jeans fabric". Its scores are then weighted by how
    common each material is for the garment category (leather trousers are much
    rarer than denim ones). The result is only a suggestion.
    """

    def __init__(self, descriptions: dict, priors: dict, model_name: Optional[str],
                 min_probability: float = 0.3, central_fraction: float = 0.6,
                 min_clip_probability: float = 0.25):
        """Initializes the classifier without loading the model yet.

        Args:
            descriptions: Maps each candidate material to the text that describes it.
            priors: Maps each garment category to the commonness of each material.
            model_name: Hugging Face CLIP model name, or None to disable the feature.
            min_probability: Below this probability the answer is "unknown".
            central_fraction: Fraction of the garment (width and height) shown to CLIP.
            min_clip_probability: CLIP must reach this before the priors are applied.
        """
        self._materials = tuple(descriptions)
        self._descriptions = descriptions
        self._priors = priors
        self._model_name = model_name
        self._min_probability = min_probability
        self._central_fraction = central_fraction
        self._min_clip_probability = min_clip_probability
        self._model = None
        self._processor = None

    def classify(self, cutout: Image.Image, garment_type: str, category: str) -> str:
        """Suggests the material of a garment.

        Args:
            cutout: RGBA image of the garment.
            garment_type: Detector label, used to build the text prompts.
            category: Wardrobe category, used to weight the materials.

        Returns:
            A material name, or "unknown" if disabled or not confident enough.
        """
        if self._model_name is None:
            return "unknown"
        self._load_model()
        garment_name = "clothing" if garment_type == "unknown" else garment_type
        prompts = [f"a close-up photo of {garment_name} made of {self._descriptions[material]}"
                   for material in self._materials]
        clip_scores = self._score(cutout, prompts)
        probabilities = self._apply_priors(clip_scores, category)
        rounded = [[round(value, 2) for value in values] for values in (clip_scores, probabilities)]
        logger.info("Materials %s | CLIP scores %s | with priors %s", self._materials, *rounded)
        if max(clip_scores) < self._min_clip_probability:
            return "unknown"  # CLIP has no clear opinion, the priors alone must not decide.
        return self._pick_material(probabilities)

    def _load_model(self) -> None:
        """Loads the CLIP model the first time it is needed."""
        if self._model is None:
            from transformers import CLIPModel, CLIPProcessor  # Heavy, optional import.
            logger.info("Loading CLIP model %s", self._model_name)
            self._model = CLIPModel.from_pretrained(self._model_name).eval()
            self._processor = CLIPProcessor.from_pretrained(self._model_name)

    def _score(self, cutout: Image.Image, prompts: list) -> list:
        """Computes the CLIP probability of each prompt for an image.

        Args:
            cutout: RGBA image of the garment.
            prompts: One text prompt per candidate material.

        Returns:
            A list of probabilities that adds up to 1.
        """
        import torch  # Heavy import, only needed when classifying.
        inputs = self._processor(text=prompts, images=self._prepare_image(cutout),
                                 return_tensors="pt", padding=True)
        with torch.no_grad():
            logits = self._model(**inputs).logits_per_image
        return logits.softmax(dim=1)[0].tolist()

    def _apply_priors(self, probabilities: list, category: str) -> list:
        """Weights the probabilities by how common each material is for the category.

        Args:
            probabilities: One CLIP probability per candidate material.
            category: Wardrobe category of the garment.

        Returns:
            The weighted probabilities, normalized to add up to 1.
        """
        prior = self._priors.get(category, {})
        weighted = [value * prior.get(material, 1.0)
                    for material, value in zip(self._materials, probabilities)]
        total = sum(weighted)
        return [value / total for value in weighted]

    def _pick_material(self, probabilities: list) -> str:
        """Chooses the most probable material if it is confident enough.

        Args:
            probabilities: One probability per candidate material.

        Returns:
            The material name, or "unknown" if the best probability is too low.
        """
        best_index = max(range(len(probabilities)), key=lambda index: probabilities[index])
        if probabilities[best_index] < self._min_probability:
            return "unknown"
        return self._materials[best_index]

    def _prepare_image(self, cutout: Image.Image) -> Image.Image:
        """Keeps the central part of the garment, where the fabric is visible.

        Args:
            cutout: RGBA image of the garment.

        Returns:
            A square RGB image of the central region.
        """
        width, height = cutout.size
        margin_x = int(width * (1 - self._central_fraction) / 2)
        margin_y = int(height * (1 - self._central_fraction) / 2)
        central = cutout.crop((margin_x, margin_y, width - margin_x, height - margin_y))
        rgba = central.convert("RGBA")
        side = max(rgba.size)
        canvas = Image.new("RGB", (side, side), (128, 128, 128))
        position = ((side - rgba.width) // 2, (side - rgba.height) // 2)
        canvas.paste(rgba.convert("RGB"), position, mask=rgba.split()[3])
        return canvas
