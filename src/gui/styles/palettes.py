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


# =============================================================================
# ORIGINAL PALETTES
# =============================================================================

# Punch palette (Light) - Original color scheme
# ["#e63946","#f1faee","#a8dadc","#457b9d","#1d3557"]
PUNCH_LIGHT = ColorPalette(
    name="Punch Light",
    primary="#457b9d",           # Cerulean
    primary_hover="#5a8caa",
    primary_pressed="#3a6a89",
    background="#f1faee",        # Honeydew
    surface="#ffffff",
    surface_alt="#e8f4e8",
    text="#1d3557",              # Oxford Navy
    text_secondary="#457b9d",
    text_on_primary="#ffffff",
    success="#2a9d8f",
    error="#e63946",             # Punch Red
    warning="#f4a261",
    border="#a8dadc",            # Frosted Blue
    border_focus="#457b9d",
    input_bg="#ffffff",
    input_border="#a8dadc",
)

# Punch palette (Dark) - Original colors adapted for dark mode
# ["#e63946","#f1faee","#a8dadc","#457b9d","#1d3557"]
PUNCH_DARK = ColorPalette(
    name="Punch Dark",
    primary="#a8dadc",           # Frosted Blue as primary
    primary_hover="#c4e8ea",
    primary_pressed="#8bc8cc",
    background="#1d3557",        # Oxford Navy
    surface="#243b5a",
    surface_alt="#2a4365",
    text="#f1faee",              # Honeydew
    text_secondary="#a8dadc",
    text_on_primary="#1d3557",
    success="#2a9d8f",
    error="#e63946",
    warning="#f4a261",
    border="#457b9d",            # Cerulean
    border_focus="#a8dadc",
    input_bg="#243b5a",
    input_border="#457b9d",
)

# Simple Light (minimal/clean)
LIGHT_PALETTE = ColorPalette(
    name="Light",
    primary="#3b82f6",
    primary_hover="#60a5fa",
    primary_pressed="#2563eb",
    background="#f8fafc",
    surface="#ffffff",
    surface_alt="#f1f5f9",
    text="#1e293b",
    text_secondary="#64748b",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#ef4444",
    warning="#f59e0b",
    border="#e2e8f0",
    border_focus="#3b82f6",
    input_bg="#ffffff",
    input_border="#cbd5e1",
)

# Simple Dark
DARK_PALETTE = ColorPalette(
    name="Dark",
    primary="#3b82f6",
    primary_hover="#60a5fa",
    primary_pressed="#2563eb",
    background="#0f172a",
    surface="#1e293b",
    surface_alt="#334155",
    text="#f1f5f9",
    text_secondary="#94a3b8",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#ef4444",
    warning="#f59e0b",
    border="#334155",
    border_focus="#3b82f6",
    input_bg="#1e293b",
    input_border="#475569",
)


# =============================================================================
# EMBER PALETTE - ["#001524","#15616d","#ffecd1","#ff7d00","#78290f"]
# =============================================================================

EMBER_LIGHT = ColorPalette(
    name="Ember Light",
    primary="#ff7d00",           # Bright Orange
    primary_hover="#ff9933",
    primary_pressed="#e67000",
    background="#ffecd1",        # Cream
    surface="#fff5e6",
    surface_alt="#ffe4c2",
    text="#001524",              # Deep Navy
    text_secondary="#15616d",    # Teal
    text_on_primary="#001524",
    success="#15616d",
    error="#78290f",             # Burnt Sienna
    warning="#ff7d00",
    border="#15616d",
    border_focus="#ff7d00",
    input_bg="#fff5e6",
    input_border="#15616d",
)

EMBER_DARK = ColorPalette(
    name="Ember Dark",
    primary="#ff7d00",           # Bright Orange
    primary_hover="#ff9933",
    primary_pressed="#e67000",
    background="#001524",        # Deep Navy
    surface="#0a2535",
    surface_alt="#15616d",
    text="#ffecd1",              # Cream
    text_secondary="#ffb366",
    text_on_primary="#001524",
    success="#15616d",
    error="#ff4444",
    warning="#ff7d00",
    border="#15616d",
    border_focus="#ff7d00",
    input_bg="#0a2535",
    input_border="#15616d",
)


# =============================================================================
# ROSE PALETTE - ["#ffe5ec","#ffc2d1","#ffb3c6","#ff8fab","#fb6f92"]
# =============================================================================

ROSE_PALETTE = ColorPalette(
    name="Rose",
    primary="#fb6f92",           # Deep Rose
    primary_hover="#ff8fab",
    primary_pressed="#e65c7f",
    background="#ffe5ec",        # Light Pink
    surface="#fff0f5",
    surface_alt="#ffc2d1",
    text="#8b2252",              # Dark Rose
    text_secondary="#ff8fab",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#dc2626",
    warning="#f59e0b",
    border="#ffb3c6",
    border_focus="#fb6f92",
    input_bg="#fff0f5",
    input_border="#ffc2d1",
)


# =============================================================================
# ROYAL PALETTE - ["#000814","#001d3d","#003566","#ffc300","#ffd60a"]
# =============================================================================

ROYAL_DARK = ColorPalette(
    name="Royal Dark",
    primary="#ffc300",           # Gold
    primary_hover="#ffd60a",
    primary_pressed="#e6b000",
    background="#000814",        # Deep Navy
    surface="#001d3d",
    surface_alt="#003566",
    text="#ffd60a",              # Bright Yellow
    text_secondary="#ffc300",
    text_on_primary="#000814",
    success="#22c55e",
    error="#ef4444",
    warning="#ffc300",
    border="#003566",
    border_focus="#ffc300",
    input_bg="#001d3d",
    input_border="#003566",
)


# =============================================================================
# SUNSET PALETTE - ["#ff6b35","#f7c59f","#efefd0","#004e89","#1a659e"]
# =============================================================================

SUNSET_PALETTE = ColorPalette(
    name="Sunset",
    primary="#1a659e",           # Ocean Blue
    primary_hover="#2a7ab8",
    primary_pressed="#004e89",
    background="#efefd0",        # Cream
    surface="#f7f7e8",
    surface_alt="#f7c59f",
    text="#004e89",              # Deep Blue
    text_secondary="#1a659e",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#ff6b35",             # Sunset Orange
    warning="#ff6b35",
    border="#f7c59f",
    border_focus="#1a659e",
    input_bg="#f7f7e8",
    input_border="#f7c59f",
)


# =============================================================================
# OLIVE PALETTE - ["#cfdbd5","#e8eddf","#f5cb5c","#242423","#333533"]
# =============================================================================

OLIVE_LIGHT = ColorPalette(
    name="Olive Light",
    primary="#f5cb5c",           # Golden Yellow
    primary_hover="#f7d67a",
    primary_pressed="#e3b94a",
    background="#e8eddf",        # Light Sage
    surface="#f4f7f0",
    surface_alt="#cfdbd5",
    text="#242423",              # Charcoal
    text_secondary="#333533",
    text_on_primary="#242423",
    success="#22c55e",
    error="#dc2626",
    warning="#f5cb5c",
    border="#cfdbd5",
    border_focus="#f5cb5c",
    input_bg="#f4f7f0",
    input_border="#cfdbd5",
)

OLIVE_DARK = ColorPalette(
    name="Olive Dark",
    primary="#f5cb5c",           # Golden Yellow
    primary_hover="#f7d67a",
    primary_pressed="#e3b94a",
    background="#242423",        # Charcoal
    surface="#333533",
    surface_alt="#444644",
    text="#e8eddf",              # Light Sage
    text_secondary="#cfdbd5",
    text_on_primary="#242423",
    success="#22c55e",
    error="#ef4444",
    warning="#f5cb5c",
    border="#444644",
    border_focus="#f5cb5c",
    input_bg="#333533",
    input_border="#555755",
)


# =============================================================================
# CRIMSON PALETTE - ["#2b2d42","#8d99ae","#edf2f4","#ef233c","#d90429"]
# =============================================================================

CRIMSON_LIGHT = ColorPalette(
    name="Crimson Light",
    primary="#d90429",           # Crimson Red
    primary_hover="#ef233c",
    primary_pressed="#b80322",
    background="#edf2f4",        # Ice White
    surface="#ffffff",
    surface_alt="#dde5e9",
    text="#2b2d42",              # Dark Navy
    text_secondary="#8d99ae",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#d90429",
    warning="#f59e0b",
    border="#8d99ae",
    border_focus="#d90429",
    input_bg="#ffffff",
    input_border="#8d99ae",
)

CRIMSON_DARK = ColorPalette(
    name="Crimson Dark",
    primary="#ef233c",           # Bright Crimson
    primary_hover="#ff4d63",
    primary_pressed="#d90429",
    background="#2b2d42",        # Dark Navy
    surface="#363852",
    surface_alt="#454866",
    text="#edf2f4",              # Ice White
    text_secondary="#8d99ae",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#ef233c",
    warning="#f59e0b",
    border="#454866",
    border_focus="#ef233c",
    input_bg="#363852",
    input_border="#555879",
)


# =============================================================================
# POPULAR PALETTES - 10 Most Beautiful and Popular
# =============================================================================

# 1. Nord - Popular Scandinavian palette
NORD_PALETTE = ColorPalette(
    name="Nord",
    primary="#88c0d0",           # Frost
    primary_hover="#8fbcbb",
    primary_pressed="#81a1c1",
    background="#2e3440",        # Polar Night
    surface="#3b4252",
    surface_alt="#434c5e",
    text="#eceff4",              # Snow Storm
    text_secondary="#d8dee9",
    text_on_primary="#2e3440",
    success="#a3be8c",
    error="#bf616a",
    warning="#ebcb8b",
    border="#4c566a",
    border_focus="#88c0d0",
    input_bg="#3b4252",
    input_border="#4c566a",
)

# 2. Dracula - Famous dark theme
DRACULA_PALETTE = ColorPalette(
    name="Dracula",
    primary="#bd93f9",           # Purple
    primary_hover="#caa9fa",
    primary_pressed="#a87df8",
    background="#282a36",        # Background
    surface="#343746",
    surface_alt="#44475a",
    text="#f8f8f2",              # Foreground
    text_secondary="#6272a4",
    text_on_primary="#282a36",
    success="#50fa7b",
    error="#ff5555",
    warning="#f1fa8c",
    border="#44475a",
    border_focus="#bd93f9",
    input_bg="#343746",
    input_border="#6272a4",
)

# 3. Monokai - Classic editor theme
MONOKAI_PALETTE = ColorPalette(
    name="Monokai",
    primary="#a6e22e",           # Green
    primary_hover="#b9f540",
    primary_pressed="#8bc926",
    background="#272822",        # Background
    surface="#3e3d32",
    surface_alt="#49483e",
    text="#f8f8f2",              # Foreground
    text_secondary="#75715e",
    text_on_primary="#272822",
    success="#a6e22e",
    error="#f92672",
    warning="#e6db74",
    border="#49483e",
    border_focus="#a6e22e",
    input_bg="#3e3d32",
    input_border="#75715e",
)

# 4. Solarized Dark - Precision colors
SOLARIZED_DARK = ColorPalette(
    name="Solarized Dark",
    primary="#268bd2",           # Blue
    primary_hover="#3ca0e8",
    primary_pressed="#1a6fb0",
    background="#002b36",        # Base03
    surface="#073642",           # Base02
    surface_alt="#094959",
    text="#839496",              # Base0
    text_secondary="#657b83",    # Base00
    text_on_primary="#002b36",
    success="#859900",
    error="#dc322f",
    warning="#b58900",
    border="#094959",
    border_focus="#268bd2",
    input_bg="#073642",
    input_border="#586e75",
)

# 5. Solarized Light
SOLARIZED_LIGHT = ColorPalette(
    name="Solarized Light",
    primary="#268bd2",           # Blue
    primary_hover="#3ca0e8",
    primary_pressed="#1a6fb0",
    background="#fdf6e3",        # Base3
    surface="#eee8d5",           # Base2
    surface_alt="#e4ddc8",
    text="#657b83",              # Base00
    text_secondary="#839496",    # Base0
    text_on_primary="#fdf6e3",
    success="#859900",
    error="#dc322f",
    warning="#b58900",
    border="#e4ddc8",
    border_focus="#268bd2",
    input_bg="#eee8d5",
    input_border="#93a1a1",
)

# 6. One Dark - Atom's popular theme
ONE_DARK = ColorPalette(
    name="One Dark",
    primary="#61afef",           # Blue
    primary_hover="#74bcf2",
    primary_pressed="#4fa3e8",
    background="#282c34",        # Background
    surface="#2c323c",
    surface_alt="#3e4451",
    text="#abb2bf",              # Foreground
    text_secondary="#5c6370",
    text_on_primary="#282c34",
    success="#98c379",
    error="#e06c75",
    warning="#e5c07b",
    border="#3e4451",
    border_focus="#61afef",
    input_bg="#2c323c",
    input_border="#5c6370",
)

# 7. Catppuccin Mocha - Modern cozy theme
CATPPUCCIN_MOCHA = ColorPalette(
    name="Catppuccin Mocha",
    primary="#89b4fa",           # Blue
    primary_hover="#a4c4fb",
    primary_pressed="#6fa3f8",
    background="#1e1e2e",        # Base
    surface="#313244",           # Surface0
    surface_alt="#45475a",       # Surface1
    text="#cdd6f4",              # Text
    text_secondary="#a6adc8",    # Subtext1
    text_on_primary="#1e1e2e",
    success="#a6e3a1",
    error="#f38ba8",
    warning="#f9e2af",
    border="#45475a",
    border_focus="#89b4fa",
    input_bg="#313244",
    input_border="#585b70",
)

# 8. Catppuccin Latte - Light version
CATPPUCCIN_LATTE = ColorPalette(
    name="Catppuccin Latte",
    primary="#1e66f5",           # Blue
    primary_hover="#4080f7",
    primary_pressed="#0a4fd3",
    background="#eff1f5",        # Base
    surface="#e6e9ef",           # Surface0
    surface_alt="#ccd0da",       # Surface1
    text="#4c4f69",              # Text
    text_secondary="#6c6f85",    # Subtext1
    text_on_primary="#eff1f5",
    success="#40a02b",
    error="#d20f39",
    warning="#df8e1d",
    border="#ccd0da",
    border_focus="#1e66f5",
    input_bg="#e6e9ef",
    input_border="#9ca0b0",
)

# 9. Gruvbox Dark - Retro groove
GRUVBOX_DARK = ColorPalette(
    name="Gruvbox Dark",
    primary="#83a598",           # Aqua
    primary_hover="#8ec07c",
    primary_pressed="#689d6a",
    background="#282828",        # Background
    surface="#3c3836",
    surface_alt="#504945",
    text="#ebdbb2",              # Foreground
    text_secondary="#a89984",
    text_on_primary="#282828",
    success="#b8bb26",
    error="#fb4934",
    warning="#fabd2f",
    border="#504945",
    border_focus="#83a598",
    input_bg="#3c3836",
    input_border="#665c54",
)

# 10. Tokyo Night - Modern Japanese aesthetic
TOKYO_NIGHT = ColorPalette(
    name="Tokyo Night",
    primary="#7aa2f7",           # Blue
    primary_hover="#89b4fa",
    primary_pressed="#6190e8",
    background="#1a1b26",        # Background
    surface="#24283b",
    surface_alt="#343b58",
    text="#c0caf5",              # Foreground
    text_secondary="#565f89",
    text_on_primary="#1a1b26",
    success="#9ece6a",
    error="#f7768e",
    warning="#e0af68",
    border="#343b58",
    border_focus="#7aa2f7",
    input_bg="#24283b",
    input_border="#565f89",
)


# =============================================================================
# BONUS PALETTES
# =============================================================================

# GitHub Dark
GITHUB_DARK = ColorPalette(
    name="GitHub Dark",
    primary="#58a6ff",           # Blue
    primary_hover="#79b8ff",
    primary_pressed="#388bfd",
    background="#0d1117",        # Background
    surface="#161b22",
    surface_alt="#21262d",
    text="#c9d1d9",              # Foreground
    text_secondary="#8b949e",
    text_on_primary="#0d1117",
    success="#3fb950",
    error="#f85149",
    warning="#d29922",
    border="#30363d",
    border_focus="#58a6ff",
    input_bg="#161b22",
    input_border="#30363d",
)

# Ocean Breeze - Calm blue tones
OCEAN_BREEZE = ColorPalette(
    name="Ocean Breeze",
    primary="#0ea5e9",           # Sky Blue
    primary_hover="#38bdf8",
    primary_pressed="#0284c7",
    background="#f0f9ff",        # Light Blue
    surface="#ffffff",
    surface_alt="#e0f2fe",
    text="#0c4a6e",              # Dark Blue
    text_secondary="#0369a1",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#ef4444",
    warning="#f59e0b",
    border="#bae6fd",
    border_focus="#0ea5e9",
    input_bg="#ffffff",
    input_border="#7dd3fc",
)

# Forest - Nature inspired
FOREST_PALETTE = ColorPalette(
    name="Forest",
    primary="#22c55e",           # Emerald
    primary_hover="#4ade80",
    primary_pressed="#16a34a",
    background="#f0fdf4",        # Light Green
    surface="#ffffff",
    surface_alt="#dcfce7",
    text="#14532d",              # Dark Green
    text_secondary="#166534",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#dc2626",
    warning="#f59e0b",
    border="#bbf7d0",
    border_focus="#22c55e",
    input_bg="#ffffff",
    input_border="#86efac",
)

# Midnight Purple
MIDNIGHT_PURPLE = ColorPalette(
    name="Midnight Purple",
    primary="#a855f7",           # Purple
    primary_hover="#c084fc",
    primary_pressed="#9333ea",
    background="#1e1b2e",        # Deep Purple
    surface="#2a2640",
    surface_alt="#3d3654",
    text="#e2e0eb",              # Light Purple
    text_secondary="#a8a3b8",
    text_on_primary="#1e1b2e",
    success="#22c55e",
    error="#f43f5e",
    warning="#f59e0b",
    border="#3d3654",
    border_focus="#a855f7",
    input_bg="#2a2640",
    input_border="#5b5378",
)

# Lavender Dreams
LAVENDER_PALETTE = ColorPalette(
    name="Lavender",
    primary="#8b5cf6",           # Violet
    primary_hover="#a78bfa",
    primary_pressed="#7c3aed",
    background="#faf5ff",        # Light Lavender
    surface="#ffffff",
    surface_alt="#f3e8ff",
    text="#4c1d95",              # Deep Purple
    text_secondary="#6b21a8",
    text_on_primary="#ffffff",
    success="#22c55e",
    error="#dc2626",
    warning="#f59e0b",
    border="#e9d5ff",
    border_focus="#8b5cf6",
    input_bg="#ffffff",
    input_border="#d8b4fe",
)

