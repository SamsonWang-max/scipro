"""紧凑布局算法"""
from typing import List
from ..base import LayoutContainer, Rect

class TightLayout:
    """紧凑布局算法（类似 Matplotlib tight_layout）"""
    
    @staticmethod
    def apply(container: LayoutContainer, available_rect: Rect) -> None:
        """应用紧凑布局"""
        if not isinstance(container, LayoutContainer):
            return
        
        # 计算所有子元素的边界
        if not container.children:
            return
        
        # 获取所有可见子元素的边界
        bounds_list = []
        for child in container.children:
            if child.visible and child.bounds:
                bounds_list.append(child.bounds)
        
        if not bounds_list:
            return
        
        # 计算整体边界
        min_x = min(b.x for b in bounds_list)
        min_y = min(b.y for b in bounds_list)
        max_x = max(b.right for b in bounds_list)
        max_y = max(b.bottom for b in bounds_list)
        
        # 计算需要的边距
        margin_x = min_x - available_rect.x
        margin_y = min_y - available_rect.y
        margin_right = available_rect.right - max_x
        margin_bottom = available_rect.bottom - max_y
        
        # 调整容器边界
        if container.bounds:
            container.bounds.x = available_rect.x + margin_x
            container.bounds.y = available_rect.y + margin_y
            container.bounds.width = max_x - min_x
            container.bounds.height = max_y - min_y

