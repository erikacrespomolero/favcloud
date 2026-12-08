'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import argparse
import random
import shutil
from pathlib import Path
from typing import Optional

import yaml

from fav.vision.deepfashion2_labels import DRESS_CATEGORY_IDS, DeepFashion2LabelBuilder

SPLIT_FOLDERS = {"train": "train", "val": "validation"}


class DeepFashion2Converter:
    """Converts the DeepFashion2 dataset into the YOLO detection format.

    Dresses are excluded by default because the wardrobe has no dress category.
    """

    def __init__(self, source_directory: Path, output_directory: Path,
                 excluded_category_ids: frozenset = DRESS_CATEGORY_IDS,
                 split_limits: Optional[dict] = None):
        """Initializes the converter.

        Args:
            source_directory: Folder that contains "train" and "validation".
            output_directory: Folder where the YOLO dataset is written.
            excluded_category_ids: DeepFashion2 category ids to ignore.
            split_limits: Maximum images per split, e.g. {"train": 20000, "val": 3000}.
        """
        self._source_directory = source_directory
        self._output_directory = output_directory
        self._split_limits = split_limits or {}
        self._label_builder = DeepFashion2LabelBuilder(excluded_category_ids)

    def convert(self) -> Path:
        """Converts the train and validation splits.

        Returns:
            The path of the generated data.yaml file.
        """
        for split, source_folder in SPLIT_FOLDERS.items():
            count = self._convert_split(split, source_folder)
            print(f"{split}: {count} images converted")
        return self._write_dataset_file()

    def _convert_split(self, split: str, source_folder: str) -> int:
        """Converts one split, using a reproducible random sample if limited.

        Args:
            split: Output split name ("train" or "val").
            source_folder: Folder name of the split in DeepFashion2.

        Returns:
            The number of converted images.
        """
        source_split = self._source_directory / source_folder
        annotation_paths = sorted((source_split / "annos").glob("*.json"))
        random.Random(0).shuffle(annotation_paths)
        limit = self._split_limits.get(split) or len(annotation_paths)
        for kind in ("images", "labels"):
            (self._output_directory / kind / split).mkdir(parents=True, exist_ok=True)
        converted = 0
        for annotation_path in annotation_paths:
            if converted >= limit:
                break
            if self._convert_image(annotation_path, source_split, split):
                converted += 1
        return converted

    def _convert_image(self, annotation_path: Path, source_split: Path, split: str) -> bool:
        """Copies one image and writes its YOLO label file.

        Args:
            annotation_path: DeepFashion2 JSON file of the image.
            source_split: Folder of the source split.
            split: Output split name.

        Returns:
            True if the image had at least one kept garment and was converted.
        """
        image_path = source_split / "image" / f"{annotation_path.stem}.jpg"
        if not image_path.exists():
            return False
        label_lines = self._label_builder.build_lines(annotation_path, image_path)
        if not label_lines:
            return False
        shutil.copy(image_path, self._output_directory / "images" / split / image_path.name)
        label_path = self._output_directory / "labels" / split / f"{annotation_path.stem}.txt"
        label_path.write_text("\n".join(label_lines))
        return True

    def _write_dataset_file(self) -> Path:
        """Writes the data.yaml file that describes the dataset to YOLO.

        Returns:
            The path of the data.yaml file.
        """
        content = {"path": str(self._output_directory.resolve()),
                   "train": "images/train", "val": "images/val",
                   "names": self._label_builder.class_names()}
        dataset_file = self._output_directory / "data.yaml"
        dataset_file.write_text(yaml.safe_dump(content, sort_keys=False))
        return dataset_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert DeepFashion2 to YOLO format.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--train-limit", type=int)
    parser.add_argument("--val-limit", type=int)
    arguments = parser.parse_args()
    limits = {"train": arguments.train_limit, "val": arguments.val_limit}
    DeepFashion2Converter(arguments.source, arguments.output, split_limits=limits).convert()
