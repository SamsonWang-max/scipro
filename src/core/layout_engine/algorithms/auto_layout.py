"""自动布局算法"""
from ..base import LayoutContainer, Rect

class AutoLayout:
    """自动布局算法"""
    
    @staticmethod
    def apply(container: LayoutContainer, available_rect: Rect) -> None:
        """应用自动布局"""
        if isinstance(container, type):
            from ..containers import GridLayout
            if isinstance(container, GridLayout):
                container.layout(available_rect)
            elif hasattr(container, 'layout'):
                container.layout(available_rect)

