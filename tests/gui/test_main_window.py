"""Tests for main window widget."""

from __future__ import annotations

import sys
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


@pytest.fixture
def main_window(qapp):
    """Create MainWindow for testing."""
    # Mock whisper module before importing main_window
    mock_whisper = MagicMock()
    mock_whisper.available_models.return_value = ["tiny", "base", "turbo"]
    mock_whisper.load_model.return_value = MagicMock()
    
    with patch.dict(sys.modules, {"whisper": mock_whisper}):
        # Clear cached imports to force re-import with mock
        modules_to_clear = [k for k in sys.modules if k.startswith("src.gui.widgets")]
        for mod in modules_to_clear:
            sys.modules.pop(mod, None)
        
        with patch("src.gui.services.hotkeys.GlobalHotkeyManager"):
            from src.gui.widgets.main_window import MainWindow
            window = MainWindow()
            yield window
            window._force_quit = True
            window.close()


def test_main_window_creation(main_window):
    """Test MainWindow can be created."""
    assert main_window is not None
    assert main_window.windowTitle() == "Whisper - Speech to Text"


def test_main_window_has_tray_icon(main_window):
    """Test MainWindow has system tray icon."""
    assert hasattr(main_window, 'tray_icon')
    assert main_window.tray_icon is not None


def test_main_window_settings_loaded(main_window):
    """Test MainWindow loads settings on init."""
    assert hasattr(main_window, 'settings')
    assert main_window.settings is not None


def test_main_window_has_theme_combo(main_window):
    """Test MainWindow has theme selector."""
    assert hasattr(main_window, 'theme_combo')
    assert main_window.theme_combo.count() >= 3  # punch, dark, light


def test_main_window_apply_text_options_lowercase(main_window):
    """Test lowercase option is applied to text."""
    main_window.lowercase_checkbox.setChecked(True)
    main_window.no_period_checkbox.setChecked(False)
    
    result = main_window._apply_text_options("Hello World.")
    assert result == "hello world."


def test_main_window_apply_text_options_no_period(main_window):
    """Test remove trailing period option."""
    main_window.lowercase_checkbox.setChecked(False)
    main_window.no_period_checkbox.setChecked(True)
    
    result = main_window._apply_text_options("Hello World.")
    assert result == "Hello World"


def test_main_window_apply_text_options_both(main_window):
    """Test both text options combined."""
    main_window.lowercase_checkbox.setChecked(True)
    main_window.no_period_checkbox.setChecked(True)
    
    result = main_window._apply_text_options("Hello World.")
    assert result == "hello world"


def test_main_window_detects_cpu_and_gpu(main_window):
    """Integration: ensure device combo lists CPU and GPU when available."""
    import torch

    device_ids = [
        main_window.device_combo.itemData(i)
        for i in range(main_window.device_combo.count())
    ]

    assert "cpu" in device_ids

    if not torch.cuda.is_available():
        pytest.skip("CUDA not available on this machine")

    assert "cuda" in device_ids

