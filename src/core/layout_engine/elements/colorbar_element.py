"""色条元素"""
from ..base import LayoutElement, Size

class ColorbarElement(LayoutElement):
    """色条元素"""
    def __init__(self, colormap, vmin, vmax, element_id=None, name="ColorbarElement"):
        super().__init__(element_id, name)
        self._colormap = colormap
        self._vmin = vmin
        self._vmax = vmax
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return Size(30, available_size.height, available_size.unit)
    
    def render(self) -> Any:
        return {"colormap": self._colormap, "vmin": self._vmin, "vmax": self._vmax}

