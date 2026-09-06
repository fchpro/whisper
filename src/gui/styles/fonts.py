"""Font configuration for Whisper GUI."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from PySide6.QtGui import QFont, QFontDatabase


@dataclass
class FontConfig:
    """Font configuration for the application."""
    
    # Font families
    family: str = "Segoe UI"
    monospace_family: str = "Consolas"
    
    # Base sizes
    size_small: int = 9
    size_normal: int = 10
    size_large: int = 12
    size_title: int = 14
    
    # Presets
    SYSTEM_FONTS: ClassVar[list[str]] = [
        "Segoe UI",      # Windows
        "SF Pro",        # macOS
        "Ubuntu",        # Ubuntu
        "Roboto",        # Android/Material
        "Helvetica Neue",
        "Arial",
    ]
    
    MONOSPACE_FONTS: ClassVar[list[str]] = [
        "Consolas",          # Windows
        "SF Mono",           # macOS
        "JetBrains Mono",    # Cross-platform
        "Fira Code",         # Cross-platform
        "Source Code Pro",   # Adobe
        "Monaco",            # macOS fallback
        "Courier New",       # Universal fallback
    ]
    
    def get_font(self, size: int | None = None, bold: bool = False) -> QFont:
        """Get a QFont with the configured family.
        
        Args:
            size: Font size (uses size_normal if None)
            bold: Whether to make the font bold
            
        Returns:
            Configured QFont instance
        """
        font = QFont(self.family, size or self.size_normal)
        if bold:
            font.setBold(True)
        return font
    
    def get_monospace_font(self, size: int | None = None) -> QFont:
        """Get a monospace QFont.
        
        Args:
            size: Font size (uses size_normal if None)
            
        Returns:
            Configured monospace QFont instance
        """
        return QFont(self.monospace_family, size or self.size_normal)
    
    def get_title_font(self) -> QFont:
        """Get font for titles/headers."""
        return self.get_font(self.size_title, bold=True)
    
    def get_small_font(self) -> QFont:
        """Get font for small text/captions."""
        return self.get_font(self.size_small)
    
    @classmethod
    def get_available_fonts(cls) -> list[str]:
        """Get list of available system fonts."""
        return sorted(QFontDatabase.families())
    
    @classmethod
    def get_first_available(cls, font_list: list[str]) -> str:
        """Get first available font from a list.
        
        Args:
            font_list: List of font names to try
            
        Returns:
            First available font name, or last in list as fallback
        """
        available = set(QFontDatabase.families())
        
        for font in font_list:
            if font in available:
                return font
        
        return font_list[-1] if font_list else "Arial"
    
    @classmethod
    def create_default(cls) -> "FontConfig":
        """Create FontConfig with best available system fonts."""
        family = cls.get_first_available(cls.SYSTEM_FONTS)
        monospace = cls.get_first_available(cls.MONOSPACE_FONTS)
        return cls(family=family, monospace_family=monospace)

