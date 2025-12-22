"""Color palettes for Whisper GUI theming."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ColorPalette:
    """A color palette definition."""
    
    name: str
    
    # Primary colors
    primary: str          # Main accent color
    primary_hover: str    # Primary on hover
    primary_pressed: str  # Primary when pressed
    
    # Background colors
    background: str       # Main window background
    surface: str          # Card/panel background
    surface_alt: str      # Alternate surface (group boxes)
    
    # Text colors
    text: str             # Primary text
    text_secondary: str   # Secondary/muted text
    text_on_primary: str  # Text on primary color
    
    # Status colors
    success: str          # Success/recording active
    error: str            # Error state
    warning: str          # Warning state
    
    # Border colors
    border: str           # Default border
    border_focus: str     # Focused element border
    
    # Input colors
    input_bg: str         # Input field background
    input_border: str     # Input field border
    
    def to_stylesheet_vars(self) -> str:
        """Generate CSS-like variable definitions for reference."""
        return f"""
        /* {self.name} Palette */
        --primary: {self.primary};
        --primary-hover: {self.primary_hover};
        --primary-pressed: {self.primary_pressed};
        --background: {self.background};
        --surface: {self.surface};
        --surface-alt: {self.surface_alt};
        --text: {self.text};
        --text-secondary: {self.text_secondary};
        --text-on-primary: {self.text_on_primary};
        --success: {self.success};
        --error: {self.error};
        --warning: {self.warning};
        --border: {self.border};
        --border-focus: {self.border_focus};
        --input-bg: {self.input_bg};
        --input-border: {self.input_border};
        """


# Punch palette - the user's requested color scheme
# --punch-red: #e63946ff; --honeydew: #f1faeeff; --frosted-blue: #a8dadcff; 
# --cerulean: #457b9dff; --oxford-navy: #1d3557ff;
PUNCH_PALETTE = ColorPalette(
    name="Punch",
    
    # Primary - Cerulean blue
    primary="#457b9d",
    primary_hover="#5a8caa",
    primary_pressed="#3a6a89",
    
    # Backgrounds
    background="#f1faee",      # Honeydew
    surface="#ffffff",
    surface_alt="#e8f4e8",     # Slightly darker honeydew
    
    # Text
    text="#1d3557",            # Oxford Navy
    text_secondary="#457b9d",  # Cerulean
    text_on_primary="#ffffff",
    
    # Status
    success="#2a9d8f",         # Teal green
    error="#e63946",           # Punch Red
    warning="#f4a261",         # Sandy orange
    
    # Borders
    border="#a8dadc",          # Frosted Blue
    border_focus="#457b9d",    # Cerulean
    
    # Inputs
    input_bg="#ffffff",
    input_border="#a8dadc",    # Frosted Blue
)


# Dark palette
DARK_PALETTE = ColorPalette(
    name="Dark",
    
    # Primary - Cerulean blue
    primary="#457b9d",
    primary_hover="#5a8caa",
    primary_pressed="#3a6a89",
    
    # Backgrounds
    background="#1a1a2e",
    surface="#16213e",
    surface_alt="#1f2940",
    
    # Text
    text="#eaeaea",
    text_secondary="#a0a0a0",
    text_on_primary="#ffffff",
    
    # Status
    success="#2a9d8f",
    error="#e63946",
    warning="#f4a261",
    
    # Borders
    border="#2a3a5a",
    border_focus="#457b9d",
    
    # Inputs
    input_bg="#1f2940",
    input_border="#2a3a5a",
)


# Light palette (minimal/clean)
LIGHT_PALETTE = ColorPalette(
    name="Light",
    
    # Primary - Blue
    primary="#3b82f6",
    primary_hover="#60a5fa",
    primary_pressed="#2563eb",
    
    # Backgrounds
    background="#f8fafc",
    surface="#ffffff",
    surface_alt="#f1f5f9",
    
    # Text
    text="#1e293b",
    text_secondary="#64748b",
    text_on_primary="#ffffff",
    
    # Status
    success="#22c55e",
    error="#ef4444",
    warning="#f59e0b",
    
    # Borders
    border="#e2e8f0",
    border_focus="#3b82f6",
    
    # Inputs
    input_bg="#ffffff",
    input_border="#cbd5e1",
)
