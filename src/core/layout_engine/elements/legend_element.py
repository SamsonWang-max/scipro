"""图例元素"""
from ..base import LayoutElement, Size

class LegendElement(LayoutElement):
    """图例元素"""
    def __init__(self, items, element_id=None, name="LegendElement"):
        super().__init__(element_id, name)
        self._items = items
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return Size(100, len(self._items) * 20, available_size.unit)
    
    def render(self) -> Any:
        return {"items": self._items}

