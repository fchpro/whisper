"""Tests for GUI styling system."""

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


def test_punch_palette_colors():
    """Test Punch palette has correct colors."""
    from src.gui.styles.palettes import PUNCH_PALETTE
    
    assert PUNCH_PALETTE.name == "Punch"
    assert PUNCH_PALETTE.primary == "#457b9d"  # Cerulean
    assert PUNCH_PALETTE.background == "#f1faee"  # Honeydew
    assert PUNCH_PALETTE.error == "#e63946"  # Punch Red
    assert PUNCH_PALETTE.border == "#a8dadc"  # Frosted Blue
    assert PUNCH_PALETTE.text == "#1d3557"  # Oxford Navy


def test_dark_palette_exists():
    """Test Dark palette exists and has required fields."""
    from src.gui.styles.palettes import DARK_PALETTE
    
    assert DARK_PALETTE.name == "Dark"
    assert DARK_PALETTE.primary is not None
    assert DARK_PALETTE.background is not None
    assert DARK_PALETTE.text is not None


def test_light_palette_exists():
    """Test Light palette exists and has required fields."""
    from src.gui.styles.palettes import LIGHT_PALETTE
    
    assert LIGHT_PALETTE.name == "Light"
    assert LIGHT_PALETTE.primary is not None
    assert LIGHT_PALETTE.background is not None


def test_palettes_dict():
    """Test PALETTES dict contains all palettes."""
    from src.gui.styles import PALETTES
    
    assert "punch" in PALETTES
    assert "dark" in PALETTES
    assert "light" in PALETTES


def test_theme_creation(qapp):
    """Test Theme can be created with defaults."""
    from src.gui.styles import Theme
    
    theme = Theme()
    assert theme.palette is not None
    assert theme.fonts is not None
    assert theme.border_radius == 6


def test_theme_stylesheet_generation(qapp):
    """Test Theme generates valid stylesheet."""
    from src.gui.styles import Theme
    
    theme = Theme()
    stylesheet = theme.generate_stylesheet()
    
    assert isinstance(stylesheet, str)
    assert len(stylesheet) > 100
    assert "QWidget" in stylesheet
    assert "QPushButton" in stylesheet
    assert "QComboBox" in stylesheet


def test_font_config_creation(qapp):
    """Test FontConfig can be created."""
    from src.gui.styles.fonts import FontConfig
    
    config = FontConfig.create_default()
    assert config.family is not None
    assert config.monospace_family is not None
    assert config.size_normal == 10


def test_font_config_get_font(qapp):
    """Test FontConfig creates QFont objects."""
    from src.gui.styles.fonts import FontConfig
    from PySide6.QtGui import QFont
    
    config = FontConfig.create_default()
    font = config.get_font(size=12, bold=True)
    
    assert isinstance(font, QFont)
    assert font.bold() is True


def test_get_theme_singleton(qapp):
    """Test get_theme returns consistent instance."""
    from src.gui.styles import get_theme, set_theme, Theme
    
    # Reset global state
    set_theme(Theme())
    
    theme1 = get_theme()
    theme2 = get_theme()
    
    assert theme1 is theme2
