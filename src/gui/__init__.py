# Whisper GUI Package
#
# Folder structure:
# - core/      - Settings, utilities
# - services/  - Hotkeys, sounds
# - styles/    - Theming, fonts, palettes
# - widgets/   - UI components
# - workers/   - Background threads

from .app import run
from .core import Settings, get_settings
from .styles import Theme, get_theme, set_theme, PALETTES

__all__ = [
    "run",
    "Settings",
    "get_settings", 
    "Theme",
    "get_theme",
    "set_theme",
    "PALETTES",
]
