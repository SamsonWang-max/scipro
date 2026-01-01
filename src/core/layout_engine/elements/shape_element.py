"""形状元素"""
from ..base import LayoutElement, Size

class ShapeElement(LayoutElement):
    """形状元素"""
    def __init__(self, shape_type, element_id=None, name="ShapeElement", **kwargs):
        super().__init__(element_id, name)
        self._shape_type = shape_type  # "rectangle", "circle", "polygon"
        self._params = kwargs
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return Size(100, 100, available_size.unit)  # 简化
    
    def render(self) -> Any:
        return {"type": self._shape_type, "params": self._params}

