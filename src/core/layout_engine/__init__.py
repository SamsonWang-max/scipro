"""
布局排版引擎模块
Layout Engine Module

提供完整的布局排版功能，支持多种布局容器、元素、约束系统和算法。
"""

from .base import (
    LayoutElement, LayoutContainer, Unit, UnitConverter,
    Point, Size, Rect, Alignment, LayoutError
)
from .layout_manager import LayoutManager
from .constraints import (
    Constraint, SizeConstraint, AlignmentConstraint,
    SpacingConstraint, AspectRatioConstraint, ConstraintSolver
)

__all__ = [
    # Base
    "LayoutElement",
    "LayoutContainer",
    "Unit",
    "UnitConverter",
    "Point",
    "Size",
    "Rect",
    "Alignment",
    "LayoutError",
    # Manager
    "LayoutManager",
    # Constraints
    "Constraint",
    "SizeConstraint",
    "AlignmentConstraint",
    "SpacingConstraint",
    "AspectRatioConstraint",
    "ConstraintSolver",
]

