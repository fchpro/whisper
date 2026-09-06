"""Background model loader thread."""

from __future__ import annotations

from loguru import logger
from PySide6.QtCore import QThread, Signal

import whisper

from ..core.utils import get_local_model_path


class ModelLoaderThread(QThread):
    """Thread to load a model in the background."""

    progress = Signal(str)
    finished = Signal(object, str, str)  # model, model_name, device
    error = Signal(str)

    def __init__(
        self, 
        model_name: str, 
        device: str, 
        parent: QThread | None = None
    ) -> None:
        super().__init__(parent)
        self.model_name = model_name
        self.device = device

    def run(self) -> None:
        """Load the model."""
        try:
            self.progress.emit(f"Loading model '{self.model_name}'...")
            logger.info(f"Preloading model: {self.model_name} on {self.device}")

            local_path = get_local_model_path(self.model_name)
            if local_path:
                model = whisper.load_model(local_path, device=self.device)
            else:
                model = whisper.load_model(self.model_name, device=self.device)

            logger.info(f"Model '{self.model_name}' loaded successfully")
            self.finished.emit(model, self.model_name, self.device)
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.error.emit(str(e))

