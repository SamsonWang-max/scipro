"""
约束系统
Constraint System

定义尺寸、对齐、间距等约束，以及约束求解器。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple

from .base import LayoutElement, Size, Rect, Alignment, Unit


class ConstraintType(Enum):
    """约束类型"""
    SIZE = auto()
    ALIGNMENT = auto()
    SPACING = auto()
    ASPECT_RATIO = auto()
    POSITION = auto()


class Constraint(ABC):
    """约束基类"""
    
    def __init__(self, constraint_type: ConstraintType, element: LayoutElement):
        """
        初始化约束
        
        Args:
            constraint_type: 约束类型
            element: 目标元素
        """
        self._type = constraint_type
        self._element = element
        self._priority: int = 0  # 优先级（越大越优先）
        self._enabled: bool = True
    
    @property
    def type(self) -> ConstraintType:
        """约束类型"""
        return self._type
    
    @property
    def element(self) -> LayoutElement:
        """目标元素"""
        return self._element
    
    @property
    def priority(self) -> int:
        """优先级"""
        return self._priority
    
    @priority.setter
    def priority(self, value: int) -> None:
        """设置优先级"""
        self._priority = value
    
    @property
    def enabled(self) -> bool:
        """是否启用"""
        return self._enabled
    
    @enabled.setter
    def enabled(self, value: bool) -> None:
        """设置启用状态"""
        self._enabled = value
    
    @abstractmethod
    def apply(self, available_rect: Rect) -> Rect:
        """
        应用约束
        
        Args:
            available_rect: 可用矩形区域
            
        Returns:
            约束后的矩形
        """
        pass
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """序列化"""
        pass


@dataclass
class SizeConstraint(Constraint):
    """尺寸约束"""
    
    def __init__(
        self,
        element: LayoutElement,
        min_width: Optional[float] = None,
        max_width: Optional[float] = None,
        min_height: Optional[float] = None,
        max_height: Optional[float] = None,
        fixed_width: Optional[float] = None,
        fixed_height: Optional[float] = None,
        width_ratio: Optional[float] = None,  # 相对于父容器的比例
        height_ratio: Optional[float] = None,
    ):
        """
        初始化尺寸约束
        
        Args:
            element: 目标元素
            min_width: 最小宽度
            max_width: 最大宽度
            min_height: 最小高度
            max_height: 最大高度
            fixed_width: 固定宽度
            fixed_height: 固定高度
            width_ratio: 宽度比例
            height_ratio: 高度比例
        """
        super().__init__(ConstraintType.SIZE, element)
        self.min_width = min_width
        self.max_width = max_width
        self.min_height = min_height
        self.max_height = max_height
        self.fixed_width = fixed_width
        self.fixed_height = fixed_height
        self.width_ratio = width_ratio
        self.height_ratio = height_ratio
    
    def apply(self, available_rect: Rect) -> Rect:
        """应用尺寸约束"""
        width = available_rect.width
        height = available_rect.height
        
        # 比例约束
        if self.width_ratio is not None:
            width = available_rect.width * self.width_ratio
        if self.height_ratio is not None:
            height = available_rect.height * self.height_ratio
        
        # 固定尺寸
        if self.fixed_width is not None:
            width = self.fixed_width
        if self.fixed_height is not None:
            height = self.fixed_height
        
        # 最小/最大约束
        if self.min_width is not None:
            width = max(width, self.min_width)
        if self.max_width is not None:
            width = min(width, self.max_width)
        
        if self.min_height is not None:
            height = max(height, self.min_height)
        if self.max_height is not None:
            height = min(height, self.max_height)
        
        return Rect(
            available_rect.x,
            available_rect.y,
            width,
            height,
            available_rect.unit
        )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "SizeConstraint",
            "element_id": self._element.id,
            "min_width": self.min_width,
            "max_width": self.max_width,
            "min_height": self.min_height,
            "max_height": self.max_height,
            "fixed_width": self.fixed_width,
            "fixed_height": self.fixed_height,
            "width_ratio": self.width_ratio,
            "height_ratio": self.height_ratio,
            "priority": self._priority,
            "enabled": self._enabled,
        }


@dataclass
class AlignmentConstraint(Constraint):
    """对齐约束"""
    
    def __init__(
        self,
        element: LayoutElement,
        horizontal: Alignment = Alignment.CENTER,
        vertical: Alignment = Alignment.CENTER,
        reference: Optional[LayoutElement] = None,
    ):
        """
        初始化对齐约束
        
        Args:
            element: 目标元素
            horizontal: 水平对齐
            vertical: 垂直对齐
            reference: 参考元素（None 表示相对于父容器）
        """
        super().__init__(ConstraintType.ALIGNMENT, element)
        self.horizontal = horizontal
        self.vertical = vertical
        self.reference = reference
    
    def apply(self, available_rect: Rect) -> Rect:
        """应用对齐约束"""
        element = self._element
        if element.bounds is None:
            return available_rect
        
        # 获取元素尺寸
        element_size = element.bounds.size
        
        # 计算位置
        x = available_rect.x
        y = available_rect.y
        
        # 水平对齐
        if self.horizontal == Alignment.LEFT:
            x = available_rect.x
        elif self.horizontal == Alignment.RIGHT:
            x = available_rect.right - element_size.width
        elif self.horizontal == Alignment.CENTER:
            x = available_rect.center_x - element_size.width / 2
        elif self.horizontal == Alignment.STRETCH:
            x = available_rect.x
            element_size.width = available_rect.width
        
        # 垂直对齐
        if self.vertical == Alignment.TOP:
            y = available_rect.y
        elif self.vertical == Alignment.BOTTOM:
            y = available_rect.bottom - element_size.height
        elif self.vertical == Alignment.CENTER:
            y = available_rect.center_y - element_size.height / 2
        elif self.vertical == Alignment.STRETCH:
            y = available_rect.y
            element_size.height = available_rect.height
        
        return Rect(x, y, element_size.width, element_size.height, available_rect.unit)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "AlignmentConstraint",
            "element_id": self._element.id,
            "horizontal": self.horizontal.name,
            "vertical": self.vertical.name,
            "reference_id": self.reference.id if self.reference else None,
            "priority": self._priority,
            "enabled": self._enabled,
        }


@dataclass
class SpacingConstraint(Constraint):
    """间距约束"""
    
    def __init__(
        self,
        element: LayoutElement,
        spacing: float = 0.0,
        direction: str = "horizontal",  # "horizontal" 或 "vertical"
        uniform: bool = False,  # 是否均匀分布
    ):
        """
        初始化间距约束
        
        Args:
            element: 目标元素
            spacing: 间距值
            direction: 方向
            uniform: 是否均匀分布
        """
        super().__init__(ConstraintType.SPACING, element)
        self.spacing = spacing
        self.direction = direction
        self.uniform = uniform
    
    def apply(self, available_rect: Rect) -> Rect:
        """应用间距约束（通常用于容器布局）"""
        # 间距约束主要在布局算法中处理
        return available_rect
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "SpacingConstraint",
            "element_id": self._element.id,
            "spacing": self.spacing,
            "direction": self.direction,
            "uniform": self.uniform,
            "priority": self._priority,
            "enabled": self._enabled,
        }


@dataclass
class AspectRatioConstraint(Constraint):
    """宽高比约束"""
    
    def __init__(
        self,
        element: LayoutElement,
        aspect_ratio: float,
        maintain: bool = True,  # 是否保持宽高比
    ):
        """
        初始化宽高比约束
        
        Args:
            element: 目标元素
            aspect_ratio: 宽高比（width / height）
            maintain: 是否保持宽高比
        """
        super().__init__(ConstraintType.ASPECT_RATIO, element)
        self.aspect_ratio = aspect_ratio
        self.maintain = maintain
    
    def apply(self, available_rect: Rect) -> Rect:
        """应用宽高比约束"""
        if not self.maintain:
            return available_rect
        
        width = available_rect.width
        height = available_rect.height
        
        current_ratio = width / height if height > 0 else 1.0
        
        if current_ratio > self.aspect_ratio:
            # 太宽，调整宽度
            width = height * self.aspect_ratio
        else:
            # 太高，调整高度
            height = width / self.aspect_ratio
        
        # 居中
        x = available_rect.center_x - width / 2
        y = available_rect.center_y - height / 2
        
        return Rect(x, y, width, height, available_rect.unit)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "AspectRatioConstraint",
            "element_id": self._element.id,
            "aspect_ratio": self.aspect_ratio,
            "maintain": self.maintain,
            "priority": self._priority,
            "enabled": self._enabled,
        }


class ConstraintSolver:
    """约束求解器"""
    
    def __init__(self):
        """初始化求解器"""
        self._constraints: List[Constraint] = []
        self._reference_lines: List[float] = []  # 参考线（像素坐标）
    
    def add_constraint(self, constraint: Constraint) -> None:
        """添加约束"""
        if constraint not in self._constraints:
            self._constraints.append(constraint)
    
    def remove_constraint(self, constraint: Constraint) -> bool:
        """移除约束"""
        if constraint in self._constraints:
            self._constraints.remove(constraint)
            return True
        return False
    
    def get_constraints(self, element: LayoutElement) -> List[Constraint]:
        """获取元素的约束"""
        return [c for c in self._constraints if c.element == element and c.enabled]
    
    def solve(
        self,
        element: LayoutElement,
        available_rect: Rect,
    ) -> Rect:
        """
        求解约束
        
        Args:
            element: 目标元素
            available_rect: 可用区域
            
        Returns:
            求解后的矩形
        """
        constraints = self.get_constraints(element)
        
        if not constraints:
            return available_rect
        
        # 按优先级排序
        constraints.sort(key=lambda c: c.priority, reverse=True)
        
        # 依次应用约束
        result = available_rect
        for constraint in constraints:
            result = constraint.apply(result)
        
        return result
    
    def add_reference_line(self, position: float, orientation: str = "vertical") -> None:
        """
        添加参考线
        
        Args:
            position: 位置（像素）
            orientation: 方向 ("vertical" 或 "horizontal")
        """
        self._reference_lines.append((position, orientation))
    
    def clear_reference_lines(self) -> None:
        """清空参考线"""
        self._reference_lines.clear()
    
    def get_reference_lines(self) -> List[Tuple[float, str]]:
        """获取参考线"""
        return self._reference_lines.copy()
    
    def clear(self) -> None:
        """清空所有约束"""
        self._constraints.clear()
        self._reference_lines.clear()

