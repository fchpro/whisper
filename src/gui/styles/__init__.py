# Styling and theming system for Whisper GUI

from .theme import Theme, get_theme, set_theme, PALETTES
from .palettes import (
    ColorPalette,
    # Original
    PUNCH_LIGHT,
    PUNCH_DARK,
    LIGHT_PALETTE,
    DARK_PALETTE,
    # Ember
    EMBER_LIGHT,
    EMBER_DARK,
    # Rose
    ROSE_PALETTE,
    # Royal
    ROYAL_DARK,
    # Sunset
    SUNSET_PALETTE,
    # Olive
    OLIVE_LIGHT,
    OLIVE_DARK,
    # Crimson
    CRIMSON_LIGHT,
    CRIMSON_DARK,
    # Popular themes
    NORD_PALETTE,
    DRACULA_PALETTE,
    MONOKAI_PALETTE,
    SOLARIZED_DARK,
    SOLARIZED_LIGHT,
    ONE_DARK,
    CATPPUCCIN_MOCHA,
    CATPPUCCIN_LATTE,
    GRUVBOX_DARK,
    TOKYO_NIGHT,
    # Bonus
    GITHUB_DARK,
    OCEAN_BREEZE,
    FOREST_PALETTE,
    MIDNIGHT_PURPLE,
    LAVENDER_PALETTE,
)

__all__ = [
    # Core theme classes
    "Theme",
    "get_theme", 
    "set_theme",
    "PALETTES",
    "ColorPalette",
    # Light themes
    "PUNCH_LIGHT",
    "LIGHT_PALETTE",
    "EMBER_LIGHT",
    "ROSE_PALETTE",
    "SUNSET_PALETTE",
    "OLIVE_LIGHT",
    "CRIMSON_LIGHT",
    "SOLARIZED_LIGHT",
    "CATPPUCCIN_LATTE",
    "OCEAN_BREEZE",
    "FOREST_PALETTE",
    "LAVENDER_PALETTE",
    # Dark themes
    "PUNCH_DARK",
    "DARK_PALETTE",
    "EMBER_DARK",
    "ROYAL_DARK",
    "OLIVE_DARK",
    "CRIMSON_DARK",
    "NORD_PALETTE",
    "DRACULA_PALETTE",
    "MONOKAI_PALETTE",
    "SOLARIZED_DARK",
    "ONE_DARK",
    "CATPPUCCIN_MOCHA",
    "GRUVBOX_DARK",
    "TOKYO_NIGHT",
    "GITHUB_DARK",
    "MIDNIGHT_PURPLE",
]

