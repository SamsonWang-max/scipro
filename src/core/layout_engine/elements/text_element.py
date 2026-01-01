"""文本元素（支持 LaTeX）"""
from typing import Any, Dict, Optional
from ..base import LayoutElement, Size

class TextElement(LayoutElement):
    """文本元素"""
    def __init__(self, text, element_id=None, name="TextElement", font_size=12, use_latex=False):
        super().__init__(element_id, name)
        self._text = text
        self._font_size = font_size
        self._use_latex = use_latex
    
    def get_preferred_size(self, available_size: Size) -> Size:
        # 简化：返回可用尺寸
        return available_size
    
    def render(self) -> Any:
        return {"text": self._text, "font_size": self._font_size, "latex": self._use_latex}

