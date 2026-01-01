"""
图表模型
Chart Model

定义图表的数据结构和配置
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4


class ChartType(Enum):
    """图表类型"""
    LINE = "line"
    SCATTER = "scatter"
    BAR = "bar"
    HISTOGRAM = "histogram"
    PIE = "pie"
    HEATMAP = "heatmap"
    CONTOUR = "contour"
    SURFACE_3D = "surface_3d"
    BOXPLOT = "boxplot"
    VIOLIN = "violin"
    AREA = "area"
    POLAR = "polar"


class ElementType(Enum):
    """图表元素类型"""
    TITLE = "title"
    AXIS = "axis"
    LEGEND = "legend"
    GRID = "grid"
    SERIES = "series"
    ANNOTATION = "annotation"
    SHAPE = "shape"


@dataclass
class Color:
    """颜色"""
    r: int = 0
    g: int = 0
    b: int = 0
    a: float = 1.0
    
    def to_hex(self) -> str:
        """转换为十六进制"""
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"
        
    def to_rgba(self) -> str:
        """转换为 RGBA 字符串"""
        return f"rgba({self.r}, {self.g}, {self.b}, {self.a})"
        
    @classmethod
    def from_hex(cls, hex_str: str) -> "Color":
        """从十六进制创建"""
        hex_str = hex_str.lstrip("#")
        return cls(
            r=int(hex_str[0:2], 16),
            g=int(hex_str[2:4], 16),
            b=int(hex_str[4:6], 16),
        )


@dataclass
class Font:
    """字体配置"""
    family: str = "sans-serif"
    size: int = 12
    weight: str = "normal"  # normal, bold
    style: str = "normal"   # normal, italic
    color: Color = field(default_factory=lambda: Color(0, 0, 0))
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "family": self.family,
            "size": self.size,
            "weight": self.weight,
            "style": self.style,
            "color": self.color.to_hex(),
        }


@dataclass
class AxisConfig:
    """坐标轴配置"""
    visible: bool = True
    label: str = ""
    label_font: Font = field(default_factory=Font)
    tick_font: Font = field(default_factory=lambda: Font(size=10))
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    auto_range: bool = True
    grid_visible: bool = True
    grid_color: Color = field(default_factory=lambda: Color(200, 200, 200))
    log_scale: bool = False
    inverted: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "visible": self.visible,
            "label": self.label,
            "label_font": self.label_font.to_dict(),
            "tick_font": self.tick_font.to_dict(),
            "min_value": self.min_value,
            "max_value": self.max_value,
            "auto_range": self.auto_range,
            "grid_visible": self.grid_visible,
            "grid_color": self.grid_color.to_hex(),
            "log_scale": self.log_scale,
            "inverted": self.inverted,
        }


@dataclass
class LegendConfig:
    """图例配置"""
    visible: bool = True
    position: str = "right"  # top, bottom, left, right
    font: Font = field(default_factory=lambda: Font(size=10))
    background_color: Optional[Color] = None
    border_visible: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "visible": self.visible,
            "position": self.position,
            "font": self.font.to_dict(),
            "background_color": self.background_color.to_hex() if self.background_color else None,
            "border_visible": self.border_visible,
        }


@dataclass
class SeriesConfig:
    """数据系列配置"""
    name: str = ""
    color: Color = field(default_factory=lambda: Color(46, 134, 171))
    visible: bool = True
    
    # 线条
    line_width: float = 1.5
    line_style: str = "solid"  # solid, dashed, dotted
    
    # 标记点
    marker_visible: bool = True
    marker_style: str = "circle"  # circle, square, triangle, diamond
    marker_size: float = 6.0
    marker_fill: bool = True
    
    # 填充
    fill_visible: bool = False
    fill_opacity: float = 0.3
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "color": self.color.to_hex(),
            "visible": self.visible,
            "line_width": self.line_width,
            "line_style": self.line_style,
            "marker_visible": self.marker_visible,
            "marker_style": self.marker_style,
            "marker_size": self.marker_size,
            "marker_fill": self.marker_fill,
            "fill_visible": self.fill_visible,
            "fill_opacity": self.fill_opacity,
        }


@dataclass
class ChartConfig:
    """图表配置"""
    # 基本设置
    width: int = 800
    height: int = 600
    title: str = ""
    title_font: Font = field(default_factory=lambda: Font(size=16, weight="bold"))
    
    # 背景
    background_color: Color = field(default_factory=lambda: Color(255, 255, 255))
    
    # 边距
    margin_top: int = 60
    margin_right: int = 40
    margin_bottom: int = 60
    margin_left: int = 60
    
    # 坐标轴
    x_axis: AxisConfig = field(default_factory=AxisConfig)
    y_axis: AxisConfig = field(default_factory=AxisConfig)
    
    # 图例
    legend: LegendConfig = field(default_factory=LegendConfig)
    
    # 数据系列
    series: List[SeriesConfig] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "title": self.title,
            "title_font": self.title_font.to_dict(),
            "background_color": self.background_color.to_hex(),
            "margin": {
                "top": self.margin_top,
                "right": self.margin_right,
                "bottom": self.margin_bottom,
                "left": self.margin_left,
            },
            "x_axis": self.x_axis.to_dict(),
            "y_axis": self.y_axis.to_dict(),
            "legend": self.legend.to_dict(),
            "series": [s.to_dict() for s in self.series],
        }


@dataclass
class ChartElement:
    """图表元素"""
    id: str = field(default_factory=lambda: str(uuid4()))
    type: ElementType = ElementType.SHAPE
    x: float = 0
    y: float = 0
    width: float = 100
    height: float = 100
    rotation: float = 0
    visible: bool = True
    locked: bool = False
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "rotation": self.rotation,
            "visible": self.visible,
            "locked": self.locked,
            "properties": self.properties,
        }


@dataclass
class Chart:
    """
    图表模型
    
    表示一个完整的图表对象
    """
    
    id: str = field(default_factory=lambda: str(uuid4()))
    chart_type: ChartType = ChartType.LINE
    name: str = "图表"
    config: ChartConfig = field(default_factory=ChartConfig)
    
    # 数据绑定
    data_source: Optional[str] = None  # 数据集名称
    x_column: Optional[str] = None
    y_columns: List[str] = field(default_factory=list)
    
    # 图表元素
    elements: List[ChartElement] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "chart_type": self.chart_type.value,
            "name": self.name,
            "config": self.config.to_dict(),
            "data_source": self.data_source,
            "x_column": self.x_column,
            "y_columns": self.y_columns,
            "elements": [e.to_dict() for e in self.elements],
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Chart":
        """从字典创建"""
        chart = cls(
            id=data.get("id", str(uuid4())),
            chart_type=ChartType(data.get("chart_type", "line")),
            name=data.get("name", "图表"),
            data_source=data.get("data_source"),
            x_column=data.get("x_column"),
            y_columns=data.get("y_columns", []),
        )
        # TODO: 解析 config 和 elements
        return chart
        
    def add_element(self, element: ChartElement) -> None:
        """添加元素"""
        self.elements.append(element)
        
    def remove_element(self, element_id: str) -> None:
        """移除元素"""
        self.elements = [e for e in self.elements if e.id != element_id]
        
    def get_element(self, element_id: str) -> Optional[ChartElement]:
        """获取元素"""
        for element in self.elements:
            if element.id == element_id:
                return element
        return None

