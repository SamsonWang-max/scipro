"""
图像对比可视化模块
Image Comparison Visualization Module

提供专业的图像对比功能
"""

from .comparison_config import ComparisonConfig, ComparisonMode, ImageMapping, AnnotationConfig
from .batch_comparison import BatchComparisonGenerator
from .comparison_layouts import (
    SideBySideLayout, StackedLayout, GridLayout,
    OverlayLayout, TabbedLayout
)
from .zoom_system import ZoomPatch, ZoomPatchManager
from .difference_viz import DifferenceCalculator, DifferenceType
from .annotation_overlay import OverlayRenderer, OverlayType

__all__ = [
    "ComparisonConfig",
    "ComparisonMode",
    "ImageMapping",
    "AnnotationConfig",
    "BatchComparisonGenerator",
    "SideBySideLayout",
    "StackedLayout",
    "GridLayout",
    "OverlayLayout",
    "TabbedLayout",
    "ZoomPatch",
    "ZoomPatchManager",
    "DifferenceCalculator",
    "DifferenceType",
    "OverlayRenderer",
    "OverlayType",
]

