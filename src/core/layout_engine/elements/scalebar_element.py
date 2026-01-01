"""比例尺元素"""
from ..base import LayoutElement, Size

class ScaleBarElement(LayoutElement):
    """比例尺元素"""
    def __init__(self, length, unit="px", element_id=None, name="ScaleBarElement"):
        super().__init__(element_id, name)
        self._length = length
        self._unit = unit
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return Size(self._length, 10, available_size.unit)
    
    def render(self) -> Any:
        return {"length": self._length, "unit": self._unit}

