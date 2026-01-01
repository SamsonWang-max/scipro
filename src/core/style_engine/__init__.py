"""
样式管理系统模块
Style Engine Module

提供完整的样式管理功能，包括颜色、字体、线条、主题、规范等。
"""

from .style_manager import StyleManager
from .color import Color, ColorPalette
from .font import FontConfig
from .line_marker import LineStyle, MarkerStyle
from .theme import Theme
from .specs import JournalSpec, ComplianceChecker

__all__ = [
    "StyleManager",
    "Color",
    "ColorPalette",
    "FontConfig",
    "LineStyle",
    "MarkerStyle",
    "Theme",
    "JournalSpec",
    "ComplianceChecker",
]

