"""绝对定位布局容器"""
from ..base import LayoutContainer, Size, Rect

class AbsoluteLayout(LayoutContainer):
    """绝对定位布局"""
    def __init__(self, element_id=None, name="AbsoluteLayout"):
        super().__init__(element_id, name)
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return available_size
    
    def layout(self, rect: Rect) -> None:
        """绝对定位不需要布局计算，元素位置由 bounds 直接指定"""
        if not self._bounds:
            self._bounds = rect
    
    def render(self) -> Any:
        if self._bounds:
            self.layout(self._bounds)
        return None

