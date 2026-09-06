"""Tests for GUI settings module."""

from __future__ import annotations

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
def settings(qapp):
    """Get a fresh settings instance for testing."""
    from src.gui.core.settings import Settings
    
    settings = Settings()
    settings._settings.clear()
    return settings


def test_settings_default_values(settings):
    """Test that settings return correct defaults."""
    assert settings.get_model() == "turbo"
    assert settings.get_language() == "en"
    assert settings.get_task() == "transcribe"
    assert settings.get_hotkey() == "ctrl+alt+a"
    assert settings.get_lowercase() is False
    assert settings.get_no_period() is False
    assert settings.get_minimize_to_tray() is True
    assert settings.get_theme() == "punch_light"


def test_settings_save_and_load(settings):
    """Test saving and loading settings."""
    settings.set_model("base.en")
    settings.set_language("de")
    settings.set_task("translate")
    settings.set_lowercase(True)
    settings.set_hotkey("ctrl+shift+r")
    settings.set_theme("dark")
    settings.sync()
    
    assert settings.get_model() == "base.en"
    assert settings.get_language() == "de"
    assert settings.get_task() == "translate"
    assert settings.get_lowercase() is True
    assert settings.get_hotkey() == "ctrl+shift+r"
    assert settings.get_theme() == "dark"


def test_settings_input_device(settings):
    """Test input device setting with int/None values."""
    assert settings.get_input_device() is None
    
    settings.set_input_device(2)
    assert settings.get_input_device() == 2
    
    settings.set_input_device(None)
    assert settings.get_input_device() is None


def test_settings_font_size(settings):
    """Test font size setting."""
    assert settings.get_font_size() == 10  # Default
    
    settings.set_font_size(14)
    assert settings.get_font_size() == 14

