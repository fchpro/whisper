# Whisper GUI Package
#
# Folder structure:
# - core/      - Settings, utilities
# - services/  - Hotkeys, sounds
# - styles/    - Theming, fonts, palettes
# - widgets/   - UI components
# - workers/   - Background threads
#
# Note: Heavy imports (app, widgets, workers) are NOT imported here
# to allow testing without torch/whisper dependencies.
# Use direct imports like: from src.gui.services.hotkeys import GlobalHotkeyManager

from .core import Settings, get_settings
from .styles import Theme, get_theme, set_theme, PALETTES

__all__ = [
    "Settings",
    "get_settings",
    "Theme",
    "get_theme",
    "set_theme",
    "PALETTES",
]

