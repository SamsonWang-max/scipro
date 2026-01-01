"""箭头/连接线元素"""
from ..base import LayoutElement, Size, Point

class ArrowElement(LayoutElement):
    """箭头元素"""
    def __init__(self, start, end, element_id=None, name="ArrowElement"):
        super().__init__(element_id, name)
        self._start = start
        self._end = end
    
    def get_preferred_size(self, available_size: Size) -> Size:
        dx = abs(self._end.x - self._start.x)
        dy = abs(self._end.y - self._start.y)
        return Size(dx, dy, available_size.unit)
    
    def render(self) -> Any:
        return {"start": self._start, "end": self._end}

