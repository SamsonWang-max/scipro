"""智能标签放置"""
from ..base import LayoutElement, Rect, Point

class SmartLabelPlacement:
    """智能标签放置算法"""
    
    @staticmethod
    def place_label(label: LayoutElement, target: LayoutElement, position="top-left") -> None:
        """放置标签"""
        if not label.bounds or not target.bounds:
            return
        
        if position == "top-left":
            label.bounds.x = target.bounds.x
            label.bounds.y = target.bounds.y - label.bounds.height - 5
        elif position == "top-right":
            label.bounds.x = target.bounds.right - label.bounds.width
            label.bounds.y = target.bounds.y - label.bounds.height - 5
        elif position == "bottom-left":
            label.bounds.x = target.bounds.x
            label.bounds.y = target.bounds.bottom + 5
        elif position == "bottom-right":
            label.bounds.x = target.bounds.right - label.bounds.width
            label.bounds.y = target.bounds.bottom + 5

