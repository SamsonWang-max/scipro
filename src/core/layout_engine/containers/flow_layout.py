"""流式布局容器"""
from ..base import LayoutContainer, Size, Rect, Unit

class FlowLayout(LayoutContainer):
    """流式布局"""
    def __init__(self, element_id=None, name="FlowLayout", spacing=0.0, unit=Unit.PIXEL):
        super().__init__(element_id, name)
        self._spacing = spacing
        self._unit = unit
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return available_size
    
    def layout(self, rect: Rect) -> None:
        if not self._bounds:
            self._bounds = rect
        x, y = rect.x, rect.y
        max_height = 0
        for child in self._children:
            if child.bounds:
                child.bounds.x = x
                child.bounds.y = y
                x += child.bounds.width + self._spacing
                max_height = max(max_height, child.bounds.height)
                if x + child.bounds.width > rect.right:
                    x = rect.x
                    y += max_height + self._spacing
                    max_height = 0
    
    def render(self) -> Any:
        if self._bounds:
            self.layout(self._bounds)
        return None

