"""Worker thread for transcription to keep UI responsive."""

from pathlib import Path

from loguru import logger
from PySide6.QtCore import QObject, QThread, Signal

from .utils import get_local_model_path


class TranscriptionWorker(QObject):
    """Worker that runs transcription in a separate thread."""

    started = Signal()
    progress = Signal(str)  # Status messages
    finished = Signal(dict)  # Result dict
    error = Signal(str)  # Error message

    def __init__(
        self,
        audio_path: str,
        model_name: str,
        language: str | None,
        task: str,
        device: str,
        preloaded_model=None,
    ):
        super().__init__()
        self.audio_path = audio_path
        self.model_name = model_name
        self.language = language
        self.task = task
        self.device = device
        self.preloaded_model = preloaded_model
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        """Perform the transcription."""
        try:
            self.started.emit()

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
            self.finished.emit(result)

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            self.error.emit(str(e))


class TranscriptionThread(QThread):
    """Thread wrapper for TranscriptionWorker."""

    started_signal = Signal()
    progress = Signal(str)
    finished_signal = Signal(dict)
    error = Signal(str)

    def __init__(
        self,
        audio_path: str,
        model_name: str,
        language: str | None,
        task: str,
        device: str,
        preloaded_model=None,
        parent=None,
    ):
        super().__init__(parent)
        self.worker = TranscriptionWorker(
            audio_path, model_name, language, task, device, preloaded_model
        )
        self.worker.started.connect(self.started_signal.emit)
        self.worker.progress.connect(self.progress.emit)
        self.worker.finished.connect(self.finished_signal.emit)
        self.worker.error.connect(self.error.emit)

    def run(self):
        self.worker.run()

    def cancel(self):
        self.worker.cancel()
