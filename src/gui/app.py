"""Whisper GUI Application entry point."""

from __future__ import annotations

import sys

from loguru import logger
from PySide6.QtWidgets import QApplication

from .core.settings import get_settings
from .styles import Theme, get_theme, set_theme, PALETTES
from .widgets.main_window import MainWindow


def configure_logging() -> None:
    """Configure loguru logging."""
    logger.remove()  # Remove default handler
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
        level="INFO",
    )


def run() -> None:
    """Run the Whisper GUI application."""
    configure_logging()
    logger.info("Starting Whisper GUI")

    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Modern cross-platform style
    
    # Set application metadata
    app.setApplicationName("Whisper")
    app.setOrganizationName("OpenAI")
    app.setApplicationVersion("1.0.0")
    
    # Don't quit when last window is closed (for tray mode)
    app.setQuitOnLastWindowClosed(False)

    # Load and apply theme
    settings = get_settings()
    theme_name = settings.get_theme()
    palette = PALETTES.get(theme_name, PALETTES["punch_light"])
    theme = Theme(palette=palette)
    set_theme(theme)
    theme.apply_to_app(app)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    run()

