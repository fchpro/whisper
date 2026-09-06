"""Microphone recording and live transcription worker."""

from __future__ import annotations

import threading

import numpy as np
from loguru import logger
from PySide6.QtCore import QThread, Signal

from ..core.utils import get_local_model_path

SAMPLE_RATE = 16000  # Whisper expects 16kHz
MAX_CONSECUTIVE_ERRORS = 3  # Max errors before giving up


class LiveTranscriptionThread(QThread):
    """Thread for microphone recording and transcription."""

    started_signal = Signal()
    progress = Signal(str)
    final_transcription = Signal(dict)
    error = Signal(str)
    level = Signal(float)
    recording_started = Signal()  # Dedicated signal for recording state

    def __init__(
        self,
        model_name: str,
        language: str | None,
        task: str,
        device: str,
        input_device: int | None,
        preloaded_model: object | None = None,
        parent: QThread | None = None,
    ) -> None:
        super().__init__(parent)
        self.model_name = model_name
        self.language = language
        self.task = task
        self.device = device
        self.input_device = input_device
        self.preloaded_model = preloaded_model
        self._should_stop = False
        self._stop_lock = threading.Lock()
        self._model: object | None = None

    def run(self) -> None:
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

        # Verify input device is available before starting
        if not self._verify_input_device(sd):
            return

        # Record audio using simple blocking approach with chunks
        audio_chunks: list[np.ndarray] = []
        chunk_duration = 0.5  # 500ms chunks
        chunk_samples = int(SAMPLE_RATE * chunk_duration)

        # Reset stop flag in case user clicked stop during model loading
        with self._stop_lock:
            self._should_stop = False
        
        logger.info("Starting microphone recording")
        self.recording_started.emit()  # Emit dedicated signal

        consecutive_errors = 0

        try:
            while not self._is_stopped():
                try:
                    # Record one chunk with timeout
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
                        consecutive_errors = 0  # Reset error counter on success

                except Exception as e:
                    error_name = type(e).__name__
                    consecutive_errors += 1
                    logger.warning(f"Recording error ({consecutive_errors}/{MAX_CONSECUTIVE_ERRORS}): {e}")
                    
                    if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                        self.error.emit(f"Recording failed: {e}")
                        return
                    
                    # Try to recover - wait a bit and retry
                    self.progress.emit("Audio device error, retrying...")
                    self.msleep(500)
                    
                    # Check if device is still available
                    if not self._verify_input_device(sd, emit_error=False):
                        self.error.emit("Audio input device disconnected")
                        return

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
        self._transcribe_audio(audio_data)

    def _verify_input_device(self, sd, emit_error: bool = True) -> bool:
        """Verify the input device is available.
        
        Args:
            sd: sounddevice module
            emit_error: Whether to emit error signal on failure
            
        Returns:
            True if device is available, False otherwise
        """
        try:
            devices = sd.query_devices()
            
            if self.input_device is not None:
                # Check if specific device exists and has input channels
                if self.input_device >= len(devices):
                    if emit_error:
                        self.error.emit(f"Input device {self.input_device} not found")
                    return False
                    
                device_info = devices[self.input_device]
                if device_info["max_input_channels"] < 1:
                    if emit_error:
                        self.error.emit(f"Device '{device_info['name']}' has no input channels")
                    return False
            else:
                # Check default input device
                try:
                    default_input = sd.query_devices(kind="input")
                    if default_input["max_input_channels"] < 1:
                        if emit_error:
                            self.error.emit("Default input device has no input channels")
                        return False
                except Exception:
                    if emit_error:
                        self.error.emit("No audio input device available")
                    return False
                    
            return True
            
        except Exception as e:
            logger.error(f"Error verifying input device: {e}")
            if emit_error:
                self.error.emit(f"Failed to verify audio device: {e}")
            return False

    def _transcribe_audio(self, audio_data: np.ndarray) -> None:
        """Transcribe the recorded audio.
        
        Args:
            audio_data: The audio data as numpy array
        """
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

    def _is_stopped(self) -> bool:
        """Thread-safe check for stop flag."""
        with self._stop_lock:
            return self._should_stop

    def stop_recording(self) -> None:
        """Signal to stop recording and transcribe."""
        logger.info("Stop recording requested")
        with self._stop_lock:
            self._should_stop = True

    def cancel(self) -> None:
        """Cancel without transcription."""
        with self._stop_lock:
            self._should_stop = True

