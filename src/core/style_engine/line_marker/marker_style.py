"""
标记样式
Marker Style

定义标记形状、大小、填充等。
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from ..color import Color


class MarkerType(Enum):
    """标记类型"""
    POINT = "."
    CIRCLE = "o"
    SQUARE = "s"
    TRIANGLE_UP = "^"
    TRIANGLE_DOWN = "v"
    TRIANGLE_LEFT = "<"
    TRIANGLE_RIGHT = ">"
    DIAMOND = "D"
    PENTAGON = "p"
    HEXAGON = "h"
    STAR = "*"
    PLUS = "+"
    X = "x"
    NONE = "none"


@dataclass
class MarkerStyle:
    """
    标记样式类
    """
    
    def __init__(
        self,
        marker_type: MarkerType = MarkerType.CIRCLE,
        size: float = 5.0,
        face_color: Optional[Color] = None,
        edge_color: Optional[Color] = None,
        edge_width: float = 1.0,
        alpha: float = 1.0,
        fill: bool = True,
    ):
        """
        初始化标记样式
        
        Args:
            marker_type: 标记类型
            size: 大小（点）
            face_color: 填充颜色
            edge_color: 边缘颜色
            edge_width: 边缘宽度
            alpha: 透明度
            fill: 是否填充
        """
        self._marker_type = marker_type if isinstance(marker_type, MarkerType) else MarkerType(marker_type)
        self._size = float(size)
        self._face_color = face_color or Color.black()
        self._edge_color = edge_color or Color.black()
        self._edge_width = float(edge_width)
        self._alpha = float(alpha)
        self._fill = bool(fill)
    
    @property
    def marker_type(self) -> MarkerType:
        """标记类型"""
        return self._marker_type
    
    @property
    def size(self) -> float:
        """大小（点）"""
        return self._size
    
    @property
    def face_color(self) -> Color:
        """填充颜色"""
        return self._face_color
    
    @property
    def edge_color(self) -> Color:
        """边缘颜色"""
        return self._edge_color
    
    @property
    def edge_width(self) -> float:
        """边缘宽度"""
        return self._edge_width
    
    @property
    def alpha(self) -> float:
        """透明度"""
        return self._alpha
    
    @property
    def fill(self) -> bool:
        """是否填充"""
        return self._fill
    
    def get_matplotlib_style(self) -> dict:
        """获取 Matplotlib 样式字典"""
        style = {
            "marker": self._marker_type.value,
            "markersize": self._size,
            "markeredgewidth": self._edge_width,
            "alpha": self._alpha,
            "fillstyle": "full" if self._fill else "none",
        }
        
        if self._fill:
            style["markerfacecolor"] = self._face_color.hex
        else:
            style["markerfacecolor"] = "none"
        
        style["markeredgecolor"] = self._edge_color.hex
        
        return style
    
    def to_dict(self) -> dict:
        """序列化"""
        return {
            "marker_type": self._marker_type.value,
            "size": self._size,
            "face_color": self._face_color.to_dict(),
            "edge_color": self._edge_color.to_dict(),
            "edge_width": self._edge_width,
            "alpha": self._alpha,
            "fill": self._fill,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "MarkerStyle":
        """从字典创建"""
        from ..color import Color
        
        return cls(
            marker_type=MarkerType(data.get("marker_type", "o")),
            size=data.get("size", 5.0),
            face_color=Color.from_dict(data.get("face_color", {})),
            edge_color=Color.from_dict(data.get("edge_color", {})),
            edge_width=data.get("edge_width", 1.0),
            alpha=data.get("alpha", 1.0),
            fill=data.get("fill", True),
        )

