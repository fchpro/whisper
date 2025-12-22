"""Microphone recording and live transcription worker."""

import numpy as np
from loguru import logger
from PySide6.QtCore import QObject, QThread, Signal, QTimer

from .utils import get_local_model_path

SAMPLE_RATE = 16000  # Whisper expects 16kHz


class LiveTranscriptionThread(QThread):
    """Thread for microphone recording and transcription."""

    started_signal = Signal()
    progress = Signal(str)
    final_transcription = Signal(dict)
    error = Signal(str)
    level = Signal(float)

    def __init__(
        self,
        model_name: str,
        language: str | None,
        task: str,
        device: str,
        input_device: int | None,
        preloaded_model=None,
        parent=None,
    ):
        super().__init__(parent)
        self.model_name = model_name
        self.language = language
        self.task = task
        self.device = device
        self.input_device = input_device
        self.preloaded_model = preloaded_model
        self._should_stop = False
        self._model = None

    def run(self):
        """Record audio and transcribe when stopped."""
        try:
            import sounddevice as sd
        except ImportError:
            self.error.emit("sounddevice not installed. Run: uv add sounddevice")
            return

        self.started_signal.emit()

        # Use preloaded model or load one
        try:
            if self.preloaded_model is not None:
                self.progress.emit(f"Using preloaded model '{self.model_name}'...")
                self._model = self.preloaded_model
            else:
                self.progress.emit(f"Loading model '{self.model_name}'...")
                import whisper

                local_path = get_local_model_path(self.model_name)
                if local_path:
                    self.progress.emit(f"Loading local model '{self.model_name}'...")
                    self._model = whisper.load_model(local_path, device=self.device)
                else:
                    self._model = whisper.load_model(self.model_name, device=self.device)
            self.progress.emit("Model loaded. Recording...")
        except Exception as e:
            self.error.emit(f"Failed to load model: {e}")
            return

        # Record audio using simple blocking approach with chunks
        audio_chunks = []
        chunk_duration = 0.5  # 500ms chunks
        chunk_samples = int(SAMPLE_RATE * chunk_duration)

        # Reset stop flag in case user clicked stop during model loading
        self._should_stop = False
        logger.info("Starting microphone recording")

        try:
            while not self._should_stop:
                # Record one chunk
                chunk = sd.rec(
                    chunk_samples,
                    samplerate=SAMPLE_RATE,
                    channels=1,
                    dtype=np.float32,
                    device=self.input_device,
                )
                sd.wait()

                if chunk is not None and len(chunk) > 0:
                    audio_chunks.append(chunk.flatten())
                    # Calculate and emit level
                    level = float(np.sqrt(np.mean(chunk ** 2)))
                    self.level.emit(level)

        except Exception as e:
            self.error.emit(f"Recording error: {e}")
            logger.error(f"Recording error: {e}")
            return

        logger.info(f"Recording stopped, captured {len(audio_chunks)} chunks")

        # Combine all audio
        if not audio_chunks:
            self.error.emit("No audio recorded")
            return

        audio_data = np.concatenate(audio_chunks)
        duration = len(audio_data) / SAMPLE_RATE
        logger.info(f"Total audio: {duration:.1f} seconds")

        if duration < 0.5:
            self.error.emit("Recording too short (< 0.5 seconds)")
            return

        # Transcribe
        try:
            self.progress.emit("Transcribing recorded audio...")
            import whisper

            result = whisper.transcribe(
                self._model,
                audio_data,
                language=self.language,
                task=self.task,
                verbose=False,
            )
            self.final_transcription.emit(result)
            logger.info("Transcription complete")
        except Exception as e:
            self.error.emit(f"Transcription error: {e}")
            logger.error(f"Transcription error: {e}")

    def stop_recording(self):
        """Signal to stop recording and transcribe."""
        logger.info("Stop recording requested")
        self._should_stop = True

    def cancel(self):
        """Cancel without transcription."""
        self._should_stop = True

