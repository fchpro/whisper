"""Global hotkey manager for Whisper GUI."""

import keyboard
from loguru import logger
from PySide6.QtCore import QObject, Signal, QThread


class HotkeyListener(QThread):
    """Background thread that listens for global hotkeys."""

    hotkey_pressed = Signal(str)  # Emits hotkey name when pressed

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._hotkeys = {}

    def register_hotkey(self, name: str, keys: str):
        """Register a hotkey combination.
        
        Args:
            name: Identifier for the hotkey
            keys: Key combination (e.g., "ctrl+alt+,")
        """
        self._hotkeys[name] = keys
        logger.info(f"Registered hotkey '{name}': {keys}")

    def run(self):
        """Start listening for hotkeys."""
        self._running = True
        
        # Register all hotkeys
        for name, keys in self._hotkeys.items():
            try:
                keyboard.add_hotkey(
                    keys,
                    lambda n=name: self._on_hotkey(n),
                    suppress=False,
                )
                logger.info(f"Hotkey '{name}' ({keys}) activated")
            except Exception as e:
                logger.error(f"Failed to register hotkey '{name}': {e}")

        # Keep thread alive
        while self._running:
            self.msleep(100)

        # Cleanup
        keyboard.unhook_all_hotkeys()
        logger.info("Hotkey listener stopped")

    def _on_hotkey(self, name: str):
        """Called when a hotkey is pressed."""
        logger.info(f"Hotkey pressed: {name}")
        self.hotkey_pressed.emit(name)

    def stop(self):
        """Stop the hotkey listener."""
        self._running = False


class GlobalHotkeyManager(QObject):
    """Manages global hotkeys for the application."""

    toggle_recording = Signal()  # Emitted when recording hotkey is pressed

    # Default hotkey for recording toggle
    RECORDING_HOTKEY = "ctrl+alt+a"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._listener = None

    def start(self):
        """Start listening for global hotkeys."""
        if self._listener is not None:
            return

        self._listener = HotkeyListener(self)
        self._listener.register_hotkey("toggle_recording", self.RECORDING_HOTKEY)
        self._listener.hotkey_pressed.connect(self._on_hotkey)
        self._listener.start()
        logger.info(f"Global hotkey manager started (Ctrl+Alt+A to toggle recording)")

    def stop(self):
        """Stop listening for global hotkeys."""
        if self._listener:
            self._listener.stop()
            self._listener.wait(2000)
            self._listener = None
            logger.info("Global hotkey manager stopped")

    def _on_hotkey(self, name: str):
        """Handle hotkey press."""
        if name == "toggle_recording":
            self.toggle_recording.emit()

