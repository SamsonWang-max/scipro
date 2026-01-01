"""对比布局基类"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Tuple, Optional
from PyQt6.QtGui import QPixmap, QPainter

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BaseComparisonLayout(ABC):
    """对比布局基类"""
    
    def __init__(self, width: int = 1920, height: int = 1080, dpi: int = 300):
        """
        初始化布局
        
        Args:
            width: 输出图像宽度
            height: 输出图像高度
            dpi: DPI
        """
        self._width = width
        self._height = height
        self._dpi = dpi
    
    @abstractmethod
    def render(
        self,
        images: List[QPixmap],
        labels: Optional[List[str]] = None,
        annotations: Optional[List[Dict[str, Any]]] = None
    ) -> QPixmap:
        """
        渲染对比图像
        
        Args:
            images: 图像列表
            labels: 标签列表
            annotations: 标注列表
            
        Returns:
            渲染后的图像
        """
        pass
    
    @abstractmethod
    def get_image_positions(self, images: List[QPixmap]) -> List[Tuple[float, float, float, float]]:
        """
        获取每个图像在输出中的位置
        
        Args:
            images: 图像列表
            
        Returns:
            位置列表 [(x, y, width, height), ...]
        """
        pass
    
    def _align_images(
        self,
        images: List[QPixmap],
        target_size: Optional[Tuple[int, int]] = None
    ) -> List[QPixmap]:
        """
        对齐图像尺寸
        
        Args:
            images: 图像列表
            target_size: 目标尺寸 (width, height)，None 表示使用最大尺寸
            
        Returns:
            对齐后的图像列表
        """
        if not images:
            return []
        
        # 确定目标尺寸
        if target_size is None:
            max_width = max(img.width() for img in images)
            max_height = max(img.height() for img in images)
            target_size = (max_width, max_height)
        
        aligned = []
        for img in images:
            if img.width() == target_size[0] and img.height() == target_size[1]:
                aligned.append(img)
            else:
                # 缩放图像
                scaled = img.scaled(
                    target_size[0], target_size[1],
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                aligned.append(scaled)
        
        return aligned

