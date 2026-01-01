"""堆叠布局容器"""
from ..base import LayoutContainer, Size, Rect, Alignment

class StackLayout(LayoutContainer):
    """堆叠布局（元素重叠）"""
    def __init__(self, element_id=None, name="StackLayout"):
        super().__init__(element_id, name)
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return available_size
    
    def layout(self, rect: Rect) -> None:
        if not self._bounds:
            self._bounds = rect
        for child in self._children:
            if child.bounds:
                child.bounds.x = rect.x
                child.bounds.y = rect.y
                child.bounds.width = rect.width
                child.bounds.height = rect.height
    
    def render(self) -> Any:
        if self._bounds:
            self.layout(self._bounds)
        return None

