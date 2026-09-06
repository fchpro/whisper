"""Settings management for Whisper GUI using QSettings."""

from __future__ import annotations

from typing import Any

from loguru import logger
from PySide6.QtCore import QSettings


class Settings:
    """Manages persistent application settings."""

    # Setting keys
    KEY_MODEL = "model"
    KEY_LANGUAGE = "language"
    KEY_TASK = "task"
    KEY_DEVICE = "device"
    KEY_INPUT_DEVICE = "input_device"
    KEY_LOWERCASE = "lowercase"
    KEY_NO_PERIOD = "no_period"
    KEY_HOTKEY = "hotkey"
    KEY_MINIMIZE_TO_TRAY = "minimize_to_tray"
    KEY_START_MINIMIZED = "start_minimized"
    KEY_WINDOW_GEOMETRY = "window_geometry"
    KEY_THEME = "theme"
    KEY_FONT_FAMILY = "font_family"
    KEY_FONT_SIZE = "font_size"

    # Default values
    DEFAULTS: dict[str, Any] = {
        KEY_MODEL: "turbo",
        KEY_LANGUAGE: "en",
        KEY_TASK: "transcribe",
        KEY_DEVICE: None,  # Auto-select best
        KEY_INPUT_DEVICE: None,  # System default
        KEY_LOWERCASE: True,
        KEY_NO_PERIOD: True,
        KEY_HOTKEY: "ctrl+alt+a",
        KEY_MINIMIZE_TO_TRAY: True,
        KEY_START_MINIMIZED: False,
        KEY_THEME: "punch_light",
        KEY_FONT_FAMILY: None,  # Use system default
        KEY_FONT_SIZE: 10,
    }

    def __init__(self) -> None:
        """Initialize settings with QSettings backend."""
        self._settings = QSettings("OpenAI", "WhisperGUI")
        logger.debug(f"Settings file: {self._settings.fileName()}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value.
        
        Args:
            key: The setting key
            default: Default value if not set (uses DEFAULTS if None)
            
        Returns:
            The setting value
        """
        if default is None:
            default = self.DEFAULTS.get(key)
        value = self._settings.value(key, default)
        
        # QSettings returns strings for booleans, convert back
        if isinstance(default, bool) and isinstance(value, str):
            return value.lower() == "true"
        
        return value

    def set(self, key: str, value: Any) -> None:
        """Set a setting value.
        
        Args:
            key: The setting key
            value: The value to store
        """
        self._settings.setValue(key, value)
        logger.debug(f"Setting saved: {key}={value}")

    def get_model(self) -> str:
        """Get the selected model name."""
        return self.get(self.KEY_MODEL)

    def set_model(self, model: str) -> None:
        """Set the selected model name."""
        self.set(self.KEY_MODEL, model)

    def get_language(self) -> str | None:
        """Get the selected language code."""
        return self.get(self.KEY_LANGUAGE)

    def set_language(self, language: str | None) -> None:
        """Set the selected language code."""
        self.set(self.KEY_LANGUAGE, language)

    def get_task(self) -> str:
        """Get the selected task (transcribe/translate)."""
        return self.get(self.KEY_TASK)

    def set_task(self, task: str) -> None:
        """Set the selected task."""
        self.set(self.KEY_TASK, task)

    def get_device(self) -> str | None:
        """Get the selected device (cuda/cpu)."""
        return self.get(self.KEY_DEVICE)

    def set_device(self, device: str) -> None:
        """Set the selected device."""
        self.set(self.KEY_DEVICE, device)

    def get_input_device(self) -> int | None:
        """Get the selected input device index."""
        value = self.get(self.KEY_INPUT_DEVICE)
        if value is None or value == "":
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None

    def set_input_device(self, device_id: int | None) -> None:
        """Set the selected input device index."""
        self.set(self.KEY_INPUT_DEVICE, device_id)

    def get_lowercase(self) -> bool:
        """Get lowercase output preference."""
        return self.get(self.KEY_LOWERCASE)

    def set_lowercase(self, enabled: bool) -> None:
        """Set lowercase output preference."""
        self.set(self.KEY_LOWERCASE, enabled)

    def get_no_period(self) -> bool:
        """Get remove trailing period preference."""
        return self.get(self.KEY_NO_PERIOD)

    def set_no_period(self, enabled: bool) -> None:
        """Set remove trailing period preference."""
        self.set(self.KEY_NO_PERIOD, enabled)

    def get_hotkey(self) -> str:
        """Get the recording toggle hotkey."""
        return self.get(self.KEY_HOTKEY)

    def set_hotkey(self, hotkey: str) -> None:
        """Set the recording toggle hotkey."""
        self.set(self.KEY_HOTKEY, hotkey)

    def get_minimize_to_tray(self) -> bool:
        """Get minimize to tray preference."""
        return self.get(self.KEY_MINIMIZE_TO_TRAY)

    def set_minimize_to_tray(self, enabled: bool) -> None:
        """Set minimize to tray preference."""
        self.set(self.KEY_MINIMIZE_TO_TRAY, enabled)

    def get_start_minimized(self) -> bool:
        """Get start minimized preference."""
        return self.get(self.KEY_START_MINIMIZED)

    def set_start_minimized(self, enabled: bool) -> None:
        """Set start minimized preference."""
        self.set(self.KEY_START_MINIMIZED, enabled)

    def save_window_geometry(self, geometry: bytes) -> None:
        """Save window geometry."""
        self.set(self.KEY_WINDOW_GEOMETRY, geometry)

    def get_window_geometry(self) -> bytes | None:
        """Get saved window geometry."""
        return self.get(self.KEY_WINDOW_GEOMETRY)

    def get_theme(self) -> str:
        """Get the current theme name."""
        return self.get(self.KEY_THEME)

    def set_theme(self, theme: str) -> None:
        """Set the current theme name."""
        self.set(self.KEY_THEME, theme)

    def get_font_family(self) -> str | None:
        """Get the custom font family."""
        return self.get(self.KEY_FONT_FAMILY)

    def set_font_family(self, family: str | None) -> None:
        """Set the custom font family."""
        self.set(self.KEY_FONT_FAMILY, family)

    def get_font_size(self) -> int:
        """Get the font size."""
        value = self.get(self.KEY_FONT_SIZE)
        try:
            return int(value)
        except (ValueError, TypeError):
            return 10

    def set_font_size(self, size: int) -> None:
        """Set the font size."""
        self.set(self.KEY_FONT_SIZE, size)

    def sync(self) -> None:
        """Force sync settings to disk."""
        self._settings.sync()


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

