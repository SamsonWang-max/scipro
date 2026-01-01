"""标签元素（(a), (b), (c) 等）"""
from ..base import LayoutElement, Size

class LabelElement(LayoutElement):
    """标签元素"""
    def __init__(self, label, element_id=None, name="LabelElement", position="top-left"):
        super().__init__(element_id, name)
        self._label = label
        self._position = position
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return Size(30, 20, available_size.unit)  # 简化
    
    def render(self) -> Any:
        return {"label": self._label, "position": self._position}

