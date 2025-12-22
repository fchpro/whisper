"""Whisper GUI Application entry point."""

import sys

from loguru import logger
from PySide6.QtWidgets import QApplication

from .main_window import MainWindow


def configure_logging():
    """Configure loguru logging."""
    logger.remove()  # Remove default handler
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
        level="INFO",
    )


def run():
    """Run the Whisper GUI application."""
    configure_logging()
    logger.info("Starting Whisper GUI")

    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Modern cross-platform style
    
    # Set application metadata
    app.setApplicationName("Whisper")
    app.setOrganizationName("OpenAI")
    app.setApplicationVersion("1.0.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    run()
