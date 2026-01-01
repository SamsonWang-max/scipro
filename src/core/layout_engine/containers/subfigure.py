"""子图容器"""
from ..base import LayoutContainer, Size, Rect

class SubFigure(LayoutContainer):
    """子图容器（用于论文中的子图）"""
    def __init__(self, element_id=None, name="SubFigure", label=None):
        super().__init__(element_id, name)
        self._label = label
    
    @property
    def label(self) -> str:
        return self._label
    
    @label.setter
    def label(self, value: str) -> None:
        self._label = value
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return available_size
    
    def render(self) -> Any:
        return None

