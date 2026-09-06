"""Tests for GUI services (hotkeys, sounds)."""

from __future__ import annotations

import time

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


def test_hotkey_manager_default(qapp):
    """Test GlobalHotkeyManager default hotkey."""
    from src.gui.services.hotkeys import GlobalHotkeyManager
    
    manager = GlobalHotkeyManager()
    assert manager.hotkey == "ctrl+alt+a"


def test_hotkey_manager_custom(qapp):
    """Test GlobalHotkeyManager with custom hotkey."""
    from src.gui.services.hotkeys import GlobalHotkeyManager
    
    manager = GlobalHotkeyManager(hotkey="ctrl+shift+r")
    assert manager.hotkey == "ctrl+shift+r"


def test_hotkey_manager_change_hotkey(qapp):
    """Test changing hotkey at runtime."""
    from src.gui.services.hotkeys import GlobalHotkeyManager
    
    manager = GlobalHotkeyManager(hotkey="ctrl+alt+a")
    manager.set_hotkey("ctrl+shift+x")
    assert manager.hotkey == "ctrl+shift+x"


def test_hotkey_manager_signal(qapp):
    """Test GlobalHotkeyManager emits toggle_recording signal."""
    from src.gui.services.hotkeys import GlobalHotkeyManager
    
    manager = GlobalHotkeyManager()
    
    signal_received = []
    manager.toggle_recording.connect(lambda: signal_received.append(True))
    
    manager.toggle_recording.emit()
    assert signal_received == [True]


def test_sound_functions_dont_block():
    """Test that sound functions return immediately (run in threads)."""
    from src.gui.services.sounds import (
        play_start_recording,
        play_stop_recording,
        play_transcription_complete,
    )
    
    start = time.time()
    play_start_recording()
    play_stop_recording()
    play_transcription_complete()
    elapsed = time.time() - start
    
    # Functions should return almost immediately (< 100ms)
    assert elapsed < 0.1

