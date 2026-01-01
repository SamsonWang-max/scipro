"""
画布容器
Canvas Container

顶层画布容器，定义尺寸、DPI、边距等。
"""

from typing import Any, Dict, Optional

from ..base import LayoutContainer, Size, Rect, Unit


class Canvas(LayoutContainer):
    """
    画布容器
    
    顶层容器，定义整个布局的尺寸和属性。
    """
    
    def __init__(
        self,
        width: float,
        height: float,
        unit: Unit = Unit.INCH,
        dpi: float = 300.0,
        margin: Optional[Rect] = None,
        element_id: Optional[str] = None,
        name: str = "Canvas",
    ):
        """
        初始化画布
        
        Args:
            width: 宽度
            height: 高度
            unit: 单位
            dpi: 分辨率
            margin: 边距
            element_id: 元素 ID
            name: 名称
        """
        super().__init__(element_id, name, visible=True)
        
        self._width = width
        self._height = height
        self._unit = unit
        self._dpi = dpi
        
        if margin is None:
            margin = Rect(0, 0, 0, 0, unit)
        self._margin = margin
        
        # 设置边界
        self._bounds = Rect(0, 0, width, height, unit)
    
    @property
    def width(self) -> float:
        """宽度"""
        return self._width
    
    @property
    def height(self) -> float:
        """高度"""
        return self._height
    
    @property
    def unit(self) -> Unit:
        """单位"""
        return self._unit
    
    @property
    def dpi(self) -> float:
        """DPI"""
        return self._dpi
    
    @property
    def margin(self) -> Rect:
        """边距"""
        return self._margin
    
    @margin.setter
    def margin(self, value: Rect) -> None:
        """设置边距"""
        self._margin = value
    
    def get_content_rect(self) -> Rect:
        """
        获取内容区域（减去边距）
        
        Returns:
            内容矩形
        """
        return Rect(
            self._margin.x,
            self._margin.y,
            self._width - self._margin.width * 2,
            self._height - self._margin.height * 2,
            self._unit
        )
    
    def get_preferred_size(self, available_size: Size) -> Size:
        """获取首选尺寸"""
        return Size(self._width, self._height, self._unit)
    
    def render(self) -> Any:
        """渲染画布"""
        # 画布本身不渲染，由子元素渲染
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化"""
        data = super().to_dict()
        data.update({
            "width": self._width,
            "height": self._height,
            "unit": self._unit.value,
            "dpi": self._dpi,
            "margin": self._margin.to_dict(),
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Canvas":
        """反序列化"""
        from ..base import Unit
        
        canvas = cls(
            width=data["width"],
            height=data["height"],
            unit=Unit(data["unit"]),
            dpi=data.get("dpi", 300.0),
            margin=Rect.from_dict(data.get("margin", {"x": 0, "y": 0, "width": 0, "height": 0, "unit": data["unit"]})),
            element_id=data.get("id"),
            name=data.get("name", "Canvas"),
        )
        
        # 恢复子元素（需要根据类型创建）
        # 这里简化处理，实际应该根据类型创建对应的元素
        
        return canvas

