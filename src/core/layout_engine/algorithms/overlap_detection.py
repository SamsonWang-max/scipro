"""重叠检测与调整"""
from typing import List, Tuple
from ..base import LayoutElement, Rect

class OverlapDetection:
    """重叠检测与调整"""
    
    @staticmethod
    def detect(elements: List[LayoutElement]) -> List[Tuple[LayoutElement, LayoutElement]]:
        """检测重叠"""
        overlaps = []
        for i, elem1 in enumerate(elements):
            if not elem1.visible or not elem1.bounds:
                continue
            for j, elem2 in enumerate(elements[i+1:], i+1):
                if not elem2.visible or not elem2.bounds:
                    continue
                if elem1.bounds.intersects(elem2.bounds):
                    overlaps.append((elem1, elem2))
        return overlaps
    
    @staticmethod
    def adjust(elements: List[LayoutElement], min_spacing: float = 10.0) -> None:
        """调整重叠元素"""
        overlaps = OverlapDetection.detect(elements)
        for elem1, elem2 in overlaps:
            if elem1.bounds and elem2.bounds:
                # 简单调整：向右移动第二个元素
                elem2.bounds.x = elem1.bounds.right + min_spacing

