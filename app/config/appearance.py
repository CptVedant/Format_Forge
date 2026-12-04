"""User appearance preferences (FR-92 through FR-97)."""

from dataclasses import dataclass
from typing import Literal

Theme = Literal["System", "Light", "Dark"]
Accent = Literal["Terracotta", "Blue", "Indigo", "Teal"]
Motion = Literal["Follow system", "On", "Reduced"]
TextSize = Literal["Standard", "Large"]

DEFAULT_THEME: Theme = "System"
DEFAULT_ACCENT: Accent = "Terracotta"
DEFAULT_MOTION: Motion = "Follow system"
DEFAULT_TEXT_SIZE: TextSize = "Standard"

ColorPair = tuple[str, str]
PALETTES: dict[Accent, dict[str, ColorPair]] = {
    "Terracotta": {
        "bg_main": ("#FAF6F0", "#1E1B18"),
        "bg_card": ("#F0E7DB", "#2A2521"),
        "accent": ("#D96B43", "#E07A5F"),
        "accent_hover": ("#C05832", "#C8644A"),
        "text_main": ("#2C2520", "#F4EFEA"),
        "text_muted": ("#7A6F67", "#A69B92"),
        "border": ("#DFD3C3", "#3D3630"),
    },
    "Blue": {
        "bg_main": ("#F4F7FB", "#0E1624"),
        "bg_card": ("#E6EEF8", "#172338"),
        "accent": ("#2563EB", "#3B82F6"),
        "accent_hover": ("#1D4ED8", "#2563EB"),
        "text_main": ("#0F172A", "#F8FAFC"),
        "text_muted": ("#475569", "#94A3B8"),
        "border": ("#CBD5E1", "#283956"),
    },
    "Indigo": {
        "bg_main": ("#F5F5FC", "#111022"),
        "bg_card": ("#EAE9F8", "#1C1A36"),
        "accent": ("#4F46E5", "#6366F1"),
        "accent_hover": ("#4338CA", "#4F46E5"),
        "text_main": ("#131126", "#F8F8FC"),
        "text_muted": ("#524E73", "#9B96BD"),
        "border": ("#D2D0EE", "#2F2C54"),
    },
    "Teal": {
        "bg_main": ("#F2F9F8", "#0C1C1B"),
        "bg_card": ("#E1F1EF", "#152B29"),
        "accent": ("#0D9488", "#14B8A6"),
        "accent_hover": ("#0F766E", "#0D9488"),
        "text_main": ("#0F2422", "#F4FBFB"),
        "text_muted": ("#4A6B68", "#8FB3AF"),
        "border": ("#C4E0DD", "#244441"),
    },
}


@dataclass
class AppearanceSettings:
    """Store appearance choices independently of output presets (FR-97)."""

    theme: Theme = DEFAULT_THEME
    accent: Accent = DEFAULT_ACCENT
    motion: Motion = DEFAULT_MOTION
    text_size: TextSize = DEFAULT_TEXT_SIZE

    def reset(self) -> None:
        """Restore the four appearance defaults (FR-96)."""
        self.theme = DEFAULT_THEME
        self.accent = DEFAULT_ACCENT
        self.motion = DEFAULT_MOTION
        self.text_size = DEFAULT_TEXT_SIZE

    @staticmethod
    def palette(accent: Accent, theme: Theme) -> dict[str, str | ColorPair]:
        """Return Light, Dark, or paired System colors (FR-92, FR-93, FR-102)."""
        colors = PALETTES[accent]
        if theme == "System":
            return {name: pair for name, pair in colors.items()}
        index = int(theme == "Dark")
        return {name: pair[index] for name, pair in colors.items()}
