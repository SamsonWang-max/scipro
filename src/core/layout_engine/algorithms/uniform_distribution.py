"""均匀分布算法"""
from ..base import LayoutContainer, Rect

class UniformDistribution:
    """均匀分布算法"""
    
    @staticmethod
    def apply(container: LayoutContainer, available_rect: Rect, direction="horizontal") -> None:
        """应用均匀分布"""
        children = [c for c in container.children if c.visible]
        if not children:
            return
        
        n = len(children)
        if direction == "horizontal":
            spacing = (available_rect.width - sum(c.bounds.width for c in children if c.bounds)) / (n + 1) if n > 1 else 0
            x = available_rect.x + spacing
            for child in children:
                if child.bounds:
                    child.bounds.x = x
                    child.bounds.y = available_rect.y
                    x += child.bounds.width + spacing
        else:
            spacing = (available_rect.height - sum(c.bounds.height for c in children if c.bounds)) / (n + 1) if n > 1 else 0
            y = available_rect.y + spacing
            for child in children:
                if child.bounds:
                    child.bounds.x = available_rect.x
                    child.bounds.y = y
                    y += child.bounds.height + spacing

