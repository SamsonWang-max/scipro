"""图像元素"""
from typing import Any, Dict, Optional
import numpy as np
from ..base import LayoutElement, Size, Rect

class ImageElement(LayoutElement):
    """图像元素"""
    def __init__(self, image_data, element_id=None, name="ImageElement", colormap=None):
        super().__init__(element_id, name)
        self._image_data = image_data
        self._colormap = colormap
    
    def get_preferred_size(self, available_size: Size) -> Size:
        if isinstance(self._image_data, np.ndarray):
            h, w = self._image_data.shape[:2]
            return Size(w, h, available_size.unit)
        return available_size
    
    def render(self) -> Any:
        return self._image_data

