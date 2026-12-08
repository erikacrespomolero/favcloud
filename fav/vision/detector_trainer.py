'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import shutil
import sys
from pathlib import Path
from typing import Optional

import yaml
from ultralytics import YOLO

from fav.config import Settings


class DetectorTrainer:
    """Fine-tunes YOLOv8 on a clothing dataset and evaluates it."""

    RUN_NAME = "fav_detector"

    def __init__(self, base_model: str = "yolov8n.pt", output_path: Optional[Path] = None,
                 runs_directory: Optional[Path] = None):
        """Initializes the trainer.

        Args:
            base_model: Pretrained YOLOv8 checkpoint used as starting point.
            output_path: Where the best weights are copied after training.
            runs_directory: Where training runs are stored (e.g. a Google Drive
                folder, so that they survive a Colab disconnection).
        """
        self._base_model = base_model
        self._output_path = output_path or Settings().detector_weights
        self._runs_directory = runs_directory

    def train(self, dataset_yaml: str, epochs: int = 50, image_size: int = 640) -> float:
        """Fine-tunes the model and stores the best weights.

        Args:
            dataset_yaml: YOLO-format dataset description file.
            epochs: Number of training epochs.
            image_size: Input image size in pixels.

        Returns:
            The mAP@0.5 obtained on the validation split.
        """
        model = YOLO(self._base_model)
        options = {"data": dataset_yaml, "epochs": epochs, "imgsz": image_size}
        if self._runs_directory is not None:
            options.update(project=str(self._runs_directory), name=self.RUN_NAME,
                           exist_ok=True)
        model.train(**options)
        return self._finish(Path(model.trainer.save_dir), dataset_yaml)

    def resume(self, last_weights: Path, dataset_yaml: str) -> float:
        """Continues an interrupted training from its last checkpoint.

        Args:
            last_weights: Path to the "last.pt" file of the interrupted run.
            dataset_yaml: YOLO-format dataset description file.

        Returns:
            The mAP@0.5 obtained on the validation split.
        """
        model = YOLO(str(last_weights))
        model.train(resume=True)
        return self._finish(Path(model.trainer.save_dir), dataset_yaml)

    def _finish(self, run_directory: Path, dataset_yaml: str) -> float:
        """Copies the best weights to the output path and evaluates them.

        Args:
            run_directory: Folder of the finished training run.
            dataset_yaml: YOLO-format dataset description file.

        Returns:
            The mAP@0.5 obtained on the validation split.
        """
        best_weights = run_directory / "weights" / "best.pt"
        best_model = YOLO(str(best_weights))
        self._check_class_names(best_model, dataset_yaml)
        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(best_weights, self._output_path)
        return float(best_model.val(data=dataset_yaml).box.map50)

    def _check_class_names(self, model: YOLO, dataset_yaml: str) -> None:
        """Makes sure the model was trained on the given dataset.

        Args:
            model: Trained model to check.
            dataset_yaml: YOLO-format dataset description file.

        Raises:
            RuntimeError: If the model classes differ from the dataset classes.
        """
        expected_names = yaml.safe_load(Path(dataset_yaml).read_text())["names"]
        if dict(model.names) != dict(expected_names):
            raise RuntimeError(
                f"The model has {len(model.names)} classes ({list(model.names.values())[:3]}...) "
                f"instead of the {len(expected_names)} of {dataset_yaml}. Weights not saved.")


if __name__ == "__main__":
    map50 = DetectorTrainer().train(sys.argv[1])
    print(f"mAP@0.5 = {map50:.3f} (project goal: 0.85)")
