"""Theme management for Whisper GUI."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from loguru import logger

from .fonts import FontConfig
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


# Available palettes - organized by category
PALETTES: dict[str, ColorPalette] = {
    # Light themes
    "punch_light": PUNCH_LIGHT,
    "light": LIGHT_PALETTE,
    "ember_light": EMBER_LIGHT,
    "rose": ROSE_PALETTE,
    "sunset": SUNSET_PALETTE,
    "olive_light": OLIVE_LIGHT,
    "crimson_light": CRIMSON_LIGHT,
    "solarized_light": SOLARIZED_LIGHT,
    "catppuccin_latte": CATPPUCCIN_LATTE,
    "ocean_breeze": OCEAN_BREEZE,
    "forest": FOREST_PALETTE,
    "lavender": LAVENDER_PALETTE,
    # Dark themes
    "punch_dark": PUNCH_DARK,
    "dark": DARK_PALETTE,
    "ember_dark": EMBER_DARK,
    "royal_dark": ROYAL_DARK,
    "olive_dark": OLIVE_DARK,
    "crimson_dark": CRIMSON_DARK,
    "nord": NORD_PALETTE,
    "dracula": DRACULA_PALETTE,
    "monokai": MONOKAI_PALETTE,
    "solarized_dark": SOLARIZED_DARK,
    "one_dark": ONE_DARK,
    "catppuccin_mocha": CATPPUCCIN_MOCHA,
    "gruvbox_dark": GRUVBOX_DARK,
    "tokyo_night": TOKYO_NIGHT,
    "github_dark": GITHUB_DARK,
    "midnight_purple": MIDNIGHT_PURPLE,
}


@dataclass
class Theme:
    """Complete theme configuration with colors and fonts."""
    
    palette: ColorPalette = field(default_factory=lambda: PUNCH_LIGHT)
    fonts: FontConfig = field(default_factory=FontConfig.create_default)
    
    # UI sizing
    border_radius: int = 6
    spacing: int = 8
    padding: int = 12
    
    def generate_stylesheet(self) -> str:
        """Generate Qt stylesheet for the entire application."""
        p = self.palette
        f = self.fonts
        r = self.border_radius
        
        return f"""
        /* ===== Global ===== */
        QWidget {{
            font-family: "{f.family}";
            font-size: {f.size_normal}pt;
            color: {p.text};
            background-color: {p.background};
        }}
        
        QMainWindow {{
            background-color: {p.background};
        }}
        
        /* ===== Group Boxes ===== */
        QGroupBox {{
            font-weight: bold;
            font-size: {f.size_normal + 1}pt;
            border: 1px solid {p.border};
            border-radius: {r}px;
            margin-top: 12px;
            padding: 16px 12px 12px 12px;
            background-color: {p.surface};
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 12px;
            padding: 0 6px;
            color: {p.text};
            background-color: {p.surface};
        }}
        
        /* ===== Labels ===== */
        QLabel {{
            color: {p.text};
            background-color: transparent;
            padding: 2px;
        }}
        
        /* ===== Buttons ===== */
        QPushButton {{
            background-color: {p.primary};
            color: {p.text_on_primary};
            border: none;
            border-radius: {r}px;
            padding: 8px 16px;
            font-weight: bold;
            min-height: 20px;
        }}
        
        QPushButton:hover {{
            background-color: {p.primary_hover};
        }}
        
        QPushButton:pressed {{
            background-color: {p.primary_pressed};
        }}
        
        QPushButton:disabled {{
            background-color: {p.border};
            color: {p.text_secondary};
        }}
        
        /* Secondary/Cancel buttons */
        QPushButton[secondary="true"] {{
            background-color: {p.surface_alt};
            color: {p.text};
            border: 1px solid {p.border};
        }}
        
        QPushButton[secondary="true"]:hover {{
            background-color: {p.border};
        }}
        
        /* ===== Line Edits ===== */
        QLineEdit {{
            background-color: {p.input_bg};
            color: {p.text};
            border: 1px solid {p.input_border};
            border-radius: {r}px;
            padding: 8px 12px;
            selection-background-color: {p.primary};
            selection-color: {p.text_on_primary};
        }}
        
        QLineEdit:focus {{
            border: 2px solid {p.border_focus};
        }}
        
        QLineEdit:disabled {{
            background-color: {p.surface_alt};
            color: {p.text_secondary};
        }}
        
        /* ===== Text Edits ===== */
        QTextEdit {{
            font-family: "{f.monospace_family}";
            font-size: {f.size_normal}pt;
            background-color: {p.input_bg};
            color: {p.text};
            border: 1px solid {p.input_border};
            border-radius: {r}px;
            padding: 8px;
            selection-background-color: {p.primary};
            selection-color: {p.text_on_primary};
        }}
        
        QTextEdit:focus {{
            border: 2px solid {p.border_focus};
        }}
        
        /* ===== Combo Boxes ===== */
        QComboBox {{
            background-color: {p.input_bg};
            color: {p.text};
            border: 1px solid {p.input_border};
            border-radius: {r}px;
            padding: 6px 12px;
            min-height: 20px;
        }}
        
        QComboBox:hover {{
            border-color: {p.border_focus};
        }}
        
        QComboBox:focus {{
            border: 2px solid {p.border_focus};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 24px;
        }}
        
        QComboBox::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid {p.text_secondary};
            margin-right: 8px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {p.surface};
            color: {p.text};
            border: 1px solid {p.border};
            border-radius: {r}px;
            selection-background-color: {p.primary};
            selection-color: {p.text_on_primary};
            padding: 4px;
        }}
        
        /* ===== Check Boxes ===== */
        QCheckBox {{
            spacing: 8px;
            color: {p.text};
            background-color: transparent;
        }}
        
        QCheckBox::indicator {{
            width: 18px;
            height: 18px;
            border: 2px solid {p.input_border};
            border-radius: 4px;
            background-color: {p.input_bg};
        }}
        
        QCheckBox::indicator:hover {{
            border-color: {p.border_focus};
        }}
        
        QCheckBox::indicator:checked {{
            background-color: {p.primary};
            border-color: {p.primary};
        }}
        
        /* ===== Radio Buttons ===== */
        QRadioButton {{
            spacing: 8px;
            color: {p.text};
            background-color: transparent;
        }}
        
        QRadioButton::indicator {{
            width: 18px;
            height: 18px;
            border: 2px solid {p.input_border};
            border-radius: 10px;
            background-color: {p.input_bg};
        }}
        
        QRadioButton::indicator:hover {{
            border-color: {p.border_focus};
        }}
        
        QRadioButton::indicator:checked {{
            background-color: {p.primary};
            border-color: {p.primary};
        }}
        
        /* ===== Progress Bars ===== */
        QProgressBar {{
            background-color: {p.surface_alt};
            border: none;
            border-radius: {r}px;
            text-align: center;
            color: {p.text};
            font-weight: bold;
            min-height: 24px;
        }}
        
        QProgressBar::chunk {{
            background-color: {p.primary};
            border-radius: {r}px;
        }}
        
        /* ===== Scroll Bars ===== */
        QScrollBar:vertical {{
            background-color: {p.surface_alt};
            width: 12px;
            border-radius: 6px;
            margin: 0;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {p.border};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {p.text_secondary};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        
        QScrollBar:horizontal {{
            background-color: {p.surface_alt};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background-color: {p.border};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background-color: {p.text_secondary};
        }}
        
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0;
        }}
        
        /* ===== Menus ===== */
        QMenu {{
            background-color: {p.surface};
            color: {p.text};
            border: 1px solid {p.border};
            border-radius: {r}px;
            padding: 4px;
        }}
        
        QMenu::item {{
            padding: 8px 24px;
            border-radius: 4px;
        }}
        
        QMenu::item:selected {{
            background-color: {p.primary};
            color: {p.text_on_primary};
        }}
        
        QMenu::separator {{
            height: 1px;
            background-color: {p.border};
            margin: 4px 8px;
        }}
        
        /* ===== Tool Tips ===== */
        QToolTip {{
            background-color: {p.text};
            color: {p.background};
            border: none;
            border-radius: 4px;
            padding: 6px 10px;
            font-size: {f.size_small}pt;
        }}
        
        /* ===== Stacked Widget ===== */
        QStackedWidget {{
            background-color: transparent;
        }}
        
        /* ===== Status Bar ===== */
        QStatusBar {{
            background-color: {p.surface_alt};
            color: {p.text_secondary};
            border-top: 1px solid {p.border};
        }}
        
        /* ===== Special Classes ===== */
        
        /* Recording button when active */
        QPushButton[recording="true"] {{
            background-color: {p.error};
            color: {p.text_on_primary};
        }}
        
        QPushButton[recording="true"]:hover {{
            background-color: #ff4d5a;
        }}
        
        /* Success state */
        QPushButton[success="true"] {{
            background-color: {p.success};
        }}
        
        /* Level meter */
        QProgressBar[level="true"]::chunk {{
            background-color: {p.success};
        }}
        """
    
    def apply_to_app(self, app: Any) -> None:
        """Apply this theme to a QApplication.
        
        Args:
            app: QApplication instance
        """
        stylesheet = self.generate_stylesheet()
        app.setStyleSheet(stylesheet)
        logger.info(f"Applied theme: {self.palette.name}")


# Global theme instance
_current_theme: Theme | None = None


def get_theme() -> Theme:
    """Get the current theme instance."""
    global _current_theme
    if _current_theme is None:
        _current_theme = Theme()
    return _current_theme


def set_theme(theme: Theme) -> None:
    """Set the current theme instance."""
    global _current_theme
    _current_theme = theme

