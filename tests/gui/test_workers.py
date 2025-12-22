"""Tests for GUI worker threads."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="module")
def qapp():
    """Create a QApplication for testing."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


def test_transcription_thread_initialization(qapp):
    """Test TranscriptionThread can be created with correct parameters."""
    from src.gui.workers import TranscriptionThread
    
    thread = TranscriptionThread(
        audio_path="/path/to/audio.wav",
        model_name="tiny",
        language="en",
        task="transcribe",
        device="cpu",
        preloaded_model=None,
    )
    
    assert thread.audio_path == "/path/to/audio.wav"
    assert thread.model_name == "tiny"
    assert thread.language == "en"
    assert thread.task == "transcribe"
    assert thread.device == "cpu"


def test_transcription_thread_cancel(qapp):
    """Test TranscriptionThread cancel flag works."""
    from src.gui.workers import TranscriptionThread
    
    thread = TranscriptionThread(
        audio_path="/path/to/audio.wav",
        model_name="tiny",
        language="en",
        task="transcribe",
        device="cpu",
    )
    
    assert thread._is_cancelled is False
    thread.cancel()
    assert thread._is_cancelled is True


def test_transcription_thread_signals(qapp):
    """Test TranscriptionThread emits correct signals."""
    from src.gui.workers import TranscriptionThread
    
    thread = TranscriptionThread(
        audio_path="/path/to/audio.wav",
        model_name="tiny",
        language="en",
        task="transcribe",
        device="cpu",
    )
    
    progress_received = []
    thread.progress.connect(lambda msg: progress_received.append(msg))
    
    thread.progress.emit("test message")
    assert progress_received == ["test message"]


def test_live_transcription_thread_initialization(qapp):
    """Test LiveTranscriptionThread can be created."""
    from src.gui.workers import LiveTranscriptionThread
    
    thread = LiveTranscriptionThread(
        model_name="tiny",
        language="en",
        task="transcribe",
        device="cpu",
        input_device=None,
        preloaded_model=None,
    )
    
    assert thread.model_name == "tiny"
    assert thread.language == "en"
    assert thread.device == "cpu"
    assert thread.input_device is None


def test_live_transcription_thread_stop_flag(qapp):
    """Test LiveTranscriptionThread stop mechanism is thread-safe."""
    from src.gui.workers import LiveTranscriptionThread
    
    thread = LiveTranscriptionThread(
        model_name="tiny",
        language="en",
        task="transcribe",
        device="cpu",
        input_device=None,
    )
    
    assert thread._is_stopped() is False
    thread.stop_recording()
    assert thread._is_stopped() is True


def test_live_transcription_signals(qapp):
    """Test LiveTranscriptionThread has all required signals."""
    from src.gui.workers import LiveTranscriptionThread
    
    thread = LiveTranscriptionThread(
        model_name="tiny",
        language="en",
        task="transcribe",
        device="cpu",
        input_device=None,
    )
    
    assert hasattr(thread, 'started_signal')
    assert hasattr(thread, 'progress')
    assert hasattr(thread, 'final_transcription')
    assert hasattr(thread, 'error')
    assert hasattr(thread, 'level')
    assert hasattr(thread, 'recording_started')


def test_model_loader_thread_initialization(qapp):
    """Test ModelLoaderThread can be initialized."""
    from src.gui.workers import ModelLoaderThread
    
    thread = ModelLoaderThread(
        model_name="tiny",
        device="cpu",
    )
    
    assert thread.model_name == "tiny"
    assert thread.device == "cpu"


def test_model_loader_thread_signals(qapp):
    """Test ModelLoaderThread has required signals."""
    from src.gui.workers import ModelLoaderThread
    
    thread = ModelLoaderThread(
        model_name="tiny",
        device="cpu",
    )
    
    assert hasattr(thread, 'progress')
    assert hasattr(thread, 'finished')
    assert hasattr(thread, 'error')


def test_transcription_with_mock_whisper(qapp):
    """Test transcription flow with mocked whisper module."""
    from src.gui.workers import TranscriptionThread
    
    mock_result = {
        "text": "Hello world",
        "language": "en",
    }
    
    with patch("src.gui.workers.transcription.whisper") as mock_whisper:
        mock_whisper.transcribe.return_value = mock_result
        mock_whisper.load_model.return_value = MagicMock()
        
        results = []
        errors = []
        
        thread = TranscriptionThread(
            audio_path="test.wav",
            model_name="tiny",
            language="en",
            task="transcribe",
            device="cpu",
        )
        
        thread.finished_signal.connect(lambda r: results.append(r))
        thread.error.connect(lambda e: errors.append(e))
        
        thread.run()
        
        assert len(results) == 1
        assert results[0]["text"] == "Hello world"
        assert len(errors) == 0


def test_transcription_cancel_before_transcribe(qapp):
    """Test cancellation is respected before transcription starts."""
    from src.gui.workers import TranscriptionThread
    
    with patch("src.gui.workers.transcription.whisper") as mock_whisper:
        mock_whisper.load_model.return_value = MagicMock()
        
        errors = []
        
        thread = TranscriptionThread(
            audio_path="test.wav",
            model_name="tiny",
            language="en",
            task="transcribe",
            device="cpu",
        )
        
        thread.error.connect(lambda e: errors.append(e))
        
        thread.cancel()
        thread.run()
        
        assert "Cancelled" in errors
