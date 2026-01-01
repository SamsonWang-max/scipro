"""
线条样式
Line Style

定义线型、线宽、颜色等。
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from ..color import Color


class LineType(Enum):
    """线型"""
    SOLID = "-"
    DASHED = "--"
    DOTTED = ":"
    DASHDOT = "-."
    NONE = "none"


@dataclass
class LineStyle:
    """
    线条样式类
    """
    
    def __init__(
        self,
        line_type: LineType = LineType.SOLID,
        width: float = 1.0,  # 点
        color: Optional[Color] = None,
        alpha: float = 1.0,
        capstyle: str = "round",  # "round", "butt", "projecting"
        joinstyle: str = "round",  # "round", "miter", "bevel"
    ):
        """
        初始化线条样式
        
        Args:
            line_type: 线型
            width: 线宽（点）
            color: 颜色
            alpha: 透明度
            capstyle: 端点样式
            joinstyle: 连接样式
        """
        self._line_type = line_type if isinstance(line_type, LineType) else LineType(line_type)
        self._width = float(width)
        self._color = color or Color.black()
        self._alpha = float(alpha)
        self._capstyle = capstyle
        self._joinstyle = joinstyle
    
    @property
    def line_type(self) -> LineType:
        """线型"""
        return self._line_type
    
    @property
    def width(self) -> float:
        """线宽（点）"""
        return self._width
    
    @property
    def color(self) -> Color:
        """颜色"""
        return self._color
    
    @property
    def alpha(self) -> float:
        """透明度"""
        return self._alpha
    
    @property
    def capstyle(self) -> str:
        """端点样式"""
        return self._capstyle
    
    @property
    def joinstyle(self) -> str:
        """连接样式"""
        return self._joinstyle
    
    def get_matplotlib_style(self) -> dict:
        """获取 Matplotlib 样式字典"""
        return {
            "linestyle": self._line_type.value,
            "linewidth": self._width,
            "color": self._color.hex,
            "alpha": self._alpha,
            "solid_capstyle": self._capstyle,
            "solid_joinstyle": self._joinstyle,
        }
    
    def to_dict(self) -> dict:
        """序列化"""
        return {
            "line_type": self._line_type.value,
            "width": self._width,
            "color": self._color.to_dict(),
            "alpha": self._alpha,
            "capstyle": self._capstyle,
            "joinstyle": self._joinstyle,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "LineStyle":
        """从字典创建"""
        from ..color import Color
        
        return cls(
            line_type=LineType(data.get("line_type", "-")),
            width=data.get("width", 1.0),
            color=Color.from_dict(data.get("color", {})),
            alpha=data.get("alpha", 1.0),
            capstyle=data.get("capstyle", "round"),
            joinstyle=data.get("joinstyle", "round"),
        )

