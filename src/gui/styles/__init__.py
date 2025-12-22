# Styling and theming system for Whisper GUI

from .theme import Theme, get_theme, set_theme, PALETTES
from .palettes import ColorPalette, PUNCH_PALETTE, DARK_PALETTE, LIGHT_PALETTE

__all__ = [
    "Theme",
    "get_theme", 
    "set_theme",
    "PALETTES",
    "ColorPalette",
    "PUNCH_PALETTE",
    "DARK_PALETTE", 
    "LIGHT_PALETTE",
]
