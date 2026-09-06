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


def test_punch_light_palette_colors():
    """Test Punch Light palette has correct colors."""
    from src.gui.styles.palettes import PUNCH_LIGHT
    
    assert PUNCH_LIGHT.name == "Punch Light"
    assert PUNCH_LIGHT.primary == "#457b9d"  # Cerulean
    assert PUNCH_LIGHT.background == "#f1faee"  # Honeydew
    assert PUNCH_LIGHT.error == "#e63946"  # Punch Red
    assert PUNCH_LIGHT.border == "#a8dadc"  # Frosted Blue
    assert PUNCH_LIGHT.text == "#1d3557"  # Oxford Navy


def test_punch_dark_palette_exists():
    """Test Punch Dark palette exists."""
    from src.gui.styles.palettes import PUNCH_DARK
    
    assert PUNCH_DARK.name == "Punch Dark"
    assert PUNCH_DARK.background == "#1d3557"  # Oxford Navy as bg
    assert PUNCH_DARK.text == "#f1faee"  # Honeydew as text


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


def test_palettes_dict_contains_core_palettes():
    """Test PALETTES dict contains core palettes."""
    from src.gui.styles import PALETTES
    
    assert "punch_light" in PALETTES
    assert "punch_dark" in PALETTES
    assert "dark" in PALETTES
    assert "light" in PALETTES


def test_palettes_dict_contains_popular_themes():
    """Test PALETTES dict contains popular themes."""
    from src.gui.styles import PALETTES
    
    # Popular dark themes
    assert "nord" in PALETTES
    assert "dracula" in PALETTES
    assert "monokai" in PALETTES
    assert "tokyo_night" in PALETTES
    assert "catppuccin_mocha" in PALETTES
    assert "one_dark" in PALETTES
    assert "gruvbox_dark" in PALETTES
    assert "github_dark" in PALETTES


def test_palettes_dict_contains_user_palettes():
    """Test PALETTES dict contains user-requested palettes."""
    from src.gui.styles import PALETTES
    
    # From user's color schemes
    assert "ember_light" in PALETTES
    assert "ember_dark" in PALETTES
    assert "rose" in PALETTES
    assert "royal_dark" in PALETTES
    assert "sunset" in PALETTES
    assert "olive_light" in PALETTES
    assert "olive_dark" in PALETTES
    assert "crimson_light" in PALETTES
    assert "crimson_dark" in PALETTES


def test_total_palette_count():
    """Test we have at least 25 palettes."""
    from src.gui.styles import PALETTES
    
    assert len(PALETTES) >= 25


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


def test_theme_with_different_palettes(qapp):
    """Test Theme works with various palettes."""
    from src.gui.styles import Theme, PALETTES
    
    for name, palette in PALETTES.items():
        theme = Theme(palette=palette)
        stylesheet = theme.generate_stylesheet()
        assert len(stylesheet) > 100, f"Failed for palette: {name}"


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

