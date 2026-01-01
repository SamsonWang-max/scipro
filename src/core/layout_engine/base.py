"""
布局引擎基础类
Layout Engine Base Classes

定义基础数据结构、单位转换、坐标系统等。
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple, Union
from abc import ABC, abstractmethod

import numpy as np


class LayoutError(Exception):
    """布局错误"""
    pass


class Unit(Enum):
    """尺寸单位"""
    PIXEL = "px"
    INCH = "in"
    CM = "cm"
    MM = "mm"
    POINT = "pt"


class Alignment(Enum):
    """对齐方式"""
    LEFT = auto()
    RIGHT = auto()
    CENTER = auto()
    TOP = auto()
    BOTTOM = auto()
    BASELINE = auto()
    STRETCH = auto()


@dataclass
class Point:
    """点坐标（左上角原点，Y 轴向下）"""
    x: float
    y: float
    unit: Unit = Unit.PIXEL
    
    def to_pixel(self, dpi: float = 100.0) -> "Point":
        """转换为像素"""
        if self.unit == Unit.PIXEL:
            return self
        
        x_px = UnitConverter.convert(self.x, self.unit, Unit.PIXEL, dpi)
        y_px = UnitConverter.convert(self.y, self.unit, Unit.PIXEL, dpi)
        return Point(x_px, y_px, Unit.PIXEL)
    
    def to_dict(self) -> Dict[str, Any]:
        return {"x": self.x, "y": self.y, "unit": self.unit.value}
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Point":
        return cls(x=data["x"], y=data["y"], unit=Unit(data.get("unit", "px")))


@dataclass
class Size:
    """尺寸"""
    width: float
    height: float
    unit: Unit = Unit.PIXEL
    
    def to_pixel(self, dpi: float = 100.0) -> "Size":
        """转换为像素"""
        if self.unit == Unit.PIXEL:
            return self
        
        w_px = UnitConverter.convert(self.width, self.unit, Unit.PIXEL, dpi)
        h_px = UnitConverter.convert(self.height, self.unit, Unit.PIXEL, dpi)
        return Size(w_px, h_px, Unit.PIXEL)
    
    def to_dict(self) -> Dict[str, Any]:
        return {"width": self.width, "height": self.height, "unit": self.unit.value}
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Size":
        return cls(
            width=data["width"],
            height=data["height"],
            unit=Unit(data.get("unit", "px"))
        )


@dataclass
class Rect:
    """矩形区域"""
    x: float
    y: float
    width: float
    height: float
    unit: Unit = Unit.PIXEL
    
    @property
    def left(self) -> float:
        return self.x
    
    @property
    def top(self) -> float:
        return self.y
    
    @property
    def right(self) -> float:
        return self.x + self.width
    
    @property
    def bottom(self) -> float:
        return self.y + self.height
    
    @property
    def center_x(self) -> float:
        return self.x + self.width / 2
    
    @property
    def center_y(self) -> float:
        return self.y + self.height / 2
    
    @property
    def center(self) -> Point:
        return Point(self.center_x, self.center_y, self.unit)
    
    @property
    def size(self) -> Size:
        return Size(self.width, self.height, self.unit)
    
    def to_pixel(self, dpi: float = 100.0) -> "Rect":
        """转换为像素"""
        if self.unit == Unit.PIXEL:
            return self
        
        px = Point(self.x, self.y, self.unit).to_pixel(dpi)
        sz = Size(self.width, self.height, self.unit).to_pixel(dpi)
        return Rect(px.x, px.y, sz.width, sz.height, Unit.PIXEL)
    
    def contains(self, point: Point) -> bool:
        """检查点是否在矩形内"""
        px = point.to_pixel() if point.unit != self.unit else point
        rect_px = self.to_pixel()
        return (rect_px.x <= px.x <= rect_px.right and
                rect_px.y <= px.y <= rect_px.bottom)
    
    def intersects(self, other: "Rect") -> bool:
        """检查是否相交"""
        r1 = self.to_pixel()
        r2 = other.to_pixel()
        return not (r1.right < r2.x or r2.right < r1.x or
                   r1.bottom < r2.y or r2.bottom < r1.y)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "unit": self.unit.value,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Rect":
        return cls(
            x=data["x"],
            y=data["y"],
            width=data["width"],
            height=data["height"],
            unit=Unit(data.get("unit", "px"))
        )


class UnitConverter:
    """单位转换器"""
    
    # 转换因子（相对于英寸）
    FACTORS = {
        Unit.INCH: 1.0,
        Unit.CM: 2.54,
        Unit.MM: 25.4,
        Unit.POINT: 72.0,
        Unit.PIXEL: None,  # 需要 DPI
    }
    
    @staticmethod
    def convert(
        value: float,
        from_unit: Unit,
        to_unit: Unit,
        dpi: float = 100.0,
    ) -> float:
        """
        转换单位
        
        Args:
            value: 值
            from_unit: 源单位
            to_unit: 目标单位
            dpi: DPI（用于像素转换）
            
        Returns:
            转换后的值
        """
        if from_unit == to_unit:
            return value
        
        # 先转换为英寸
        if from_unit == Unit.PIXEL:
            inches = value / dpi
        else:
            inches = value / UnitConverter.FACTORS[from_unit]
        
        # 从英寸转换为目标单位
        if to_unit == Unit.PIXEL:
            return inches * dpi
        else:
            return inches * UnitConverter.FACTORS[to_unit]
    
    @staticmethod
    def convert_point(point: Point, to_unit: Unit, dpi: float = 100.0) -> Point:
        """转换点坐标"""
        x = UnitConverter.convert(point.x, point.unit, to_unit, dpi)
        y = UnitConverter.convert(point.y, point.unit, to_unit, dpi)
        return Point(x, y, to_unit)
    
    @staticmethod
    def convert_size(size: Size, to_unit: Unit, dpi: float = 100.0) -> Size:
        """转换尺寸"""
        w = UnitConverter.convert(size.width, size.unit, to_unit, dpi)
        h = UnitConverter.convert(size.height, size.unit, to_unit, dpi)
        return Size(w, h, to_unit)


class LayoutElement(ABC):
    """
    布局元素基类
    
    所有布局元素的抽象基类。
    """
    
    def __init__(
        self,
        element_id: Optional[str] = None,
        name: str = "",
        visible: bool = True,
    ):
        """
        初始化元素
        
        Args:
            element_id: 元素 ID
            name: 元素名称
            visible: 是否可见
        """
        from uuid import uuid4
        
        self._id = element_id or str(uuid4())
        self._name = name
        self._visible = visible
        self._bounds: Optional[Rect] = None
        self._parent: Optional["LayoutContainer"] = None
        self._z_order: int = 0
    
    @property
    def id(self) -> str:
        """元素 ID"""
        return self._id
    
    @property
    def name(self) -> str:
        """元素名称"""
        return self._name
    
    @name.setter
    def name(self, value: str) -> None:
        """设置名称"""
        self._name = value
    
    @property
    def visible(self) -> bool:
        """是否可见"""
        return self._visible
    
    @visible.setter
    def visible(self, value: bool) -> None:
        """设置可见性"""
        self._visible = value
    
    @property
    def bounds(self) -> Optional[Rect]:
        """边界矩形"""
        return self._bounds
    
    @bounds.setter
    def bounds(self, value: Optional[Rect]) -> None:
        """设置边界"""
        self._bounds = value
    
    @property
    def parent(self) -> Optional["LayoutContainer"]:
        """父容器"""
        return self._parent
    
    @parent.setter
    def parent(self, value: Optional["LayoutContainer"]) -> None:
        """设置父容器"""
        self._parent = value
    
    @property
    def z_order(self) -> int:
        """Z 顺序"""
        return self._z_order
    
    @z_order.setter
    def z_order(self, value: int) -> None:
        """设置 Z 顺序"""
        self._z_order = value
    
    @abstractmethod
    def get_preferred_size(self, available_size: Size) -> Size:
        """
        获取首选尺寸
        
        Args:
            available_size: 可用尺寸
            
        Returns:
            首选尺寸
        """
        pass
    
    @abstractmethod
    def render(self) -> Any:
        """
        渲染元素
        
        Returns:
            渲染结果
        """
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "id": self._id,
            "name": self._name,
            "type": self.__class__.__name__,
            "visible": self._visible,
            "bounds": self._bounds.to_dict() if self._bounds else None,
            "z_order": self._z_order,
        }
    
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LayoutElement":
        """从字典反序列化"""
        pass


class LayoutContainer(LayoutElement):
    """
    布局容器基类
    
    可以包含其他元素的容器。
    """
    
    def __init__(
        self,
        element_id: Optional[str] = None,
        name: str = "",
        visible: bool = True,
        padding: Optional[Rect] = None,
        margin: Optional[Rect] = None,
    ):
        """
        初始化容器
        
        Args:
            element_id: 元素 ID
            name: 容器名称
            visible: 是否可见
            padding: 内边距
            margin: 外边距
        """
        super().__init__(element_id, name, visible)
        self._children: List[LayoutElement] = []
        self._padding = padding or Rect(0, 0, 0, 0)
        self._margin = margin or Rect(0, 0, 0, 0)
    
    @property
    def children(self) -> List[LayoutElement]:
        """子元素列表"""
        return self._children
    
    @property
    def padding(self) -> Rect:
        """内边距"""
        return self._padding
    
    @padding.setter
    def padding(self, value: Rect) -> None:
        """设置内边距"""
        self._padding = value
    
    @property
    def margin(self) -> Rect:
        """外边距"""
        return self._margin
    
    @margin.setter
    def margin(self, value: Rect) -> None:
        """设置外边距"""
        self._margin = value
    
    def add_child(self, child: LayoutElement) -> None:
        """添加子元素"""
        if child not in self._children:
            self._children.append(child)
            child.parent = self
    
    def remove_child(self, child: LayoutElement) -> bool:
        """移除子元素"""
        if child in self._children:
            self._children.remove(child)
            child.parent = None
            return True
        return False
    
    def clear_children(self) -> None:
        """清空子元素"""
        for child in self._children:
            child.parent = None
        self._children.clear()
    
    def get_child_by_id(self, element_id: str) -> Optional[LayoutElement]:
        """根据 ID 获取子元素"""
        for child in self._children:
            if child.id == element_id:
                return child
            if isinstance(child, LayoutContainer):
                found = child.get_child_by_id(element_id)
                if found:
                    return found
        return None
    
    def get_preferred_size(self, available_size: Size) -> Size:
        """获取首选尺寸（由子类实现）"""
        return available_size
    
    def render(self) -> Any:
        """渲染容器（由子类实现）"""
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        data = super().to_dict()
        data.update({
            "padding": self._padding.to_dict(),
            "margin": self._margin.to_dict(),
            "children": [child.to_dict() for child in self._children],
        })
        return data

