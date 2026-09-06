"""Worker thread for file transcription."""

from __future__ import annotations

from pathlib import Path

from loguru import logger
from PySide6.QtCore import QThread, Signal

from ..core.utils import get_local_model_path


class TranscriptionThread(QThread):
    """Thread for file transcription."""

    started_signal = Signal()
    progress = Signal(str)  # Status messages
    finished_signal = Signal(dict)  # Result dict
    error = Signal(str)  # Error message

    def __init__(
        self,
        audio_path: str,
        model_name: str,
        language: str | None,
        task: str,
        device: str,
        preloaded_model: object | None = None,
        parent: QThread | None = None,
    ) -> None:
        super().__init__(parent)
        self.audio_path = audio_path
        self.model_name = model_name
        self.language = language
        self.task = task
        self.device = device
        self.preloaded_model = preloaded_model
        self._is_cancelled = False

    def cancel(self) -> None:
        """Request cancellation of transcription."""
        self._is_cancelled = True

    def run(self) -> None:
        """Perform the transcription."""
        try:
            self.started_signal.emit()

            import whisper

            # Use preloaded model if available
            if self.preloaded_model is not None:
                self.progress.emit(f"Using preloaded model '{self.model_name}'...")
                logger.info(f"Using preloaded model: {self.model_name}")
                model = self.preloaded_model
            else:
                self.progress.emit(f"Loading model '{self.model_name}'...")
                logger.info(f"Loading model: {self.model_name}")
                local_path = get_local_model_path(self.model_name)
                if local_path:
                    self.progress.emit(f"Loading local model '{self.model_name}'...")
                    model = whisper.load_model(local_path, device=self.device)
                else:
                    model = whisper.load_model(self.model_name, device=self.device)

            if self._is_cancelled:
                self.error.emit("Cancelled")
                return

            self.progress.emit(f"Transcribing: {Path(self.audio_path).name}...")
            logger.info(f"Transcribing: {self.audio_path}")

            result = whisper.transcribe(
                model,
                self.audio_path,
                language=self.language,
                task=self.task,
                verbose=False,
            )

            if self._is_cancelled:
                self.error.emit("Cancelled")
                return

            logger.info("Transcription complete")
            self.finished_signal.emit(result)

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            self.error.emit(str(e))

