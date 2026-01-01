"""叠加对比布局"""
from typing import List, Optional, Tuple
from PyQt6.QtGui import QPixmap, QPainter, QColor
from PyQt6.QtCore import Qt

from .base_layout import BaseComparisonLayout

from src.utils.logger import get_logger

logger = get_logger(__name__)


class OverlayLayout(BaseComparisonLayout):
    """叠加对比布局（透明度混合）"""
    
    def __init__(
        self,
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300,
        alpha: float = 0.5
    ):
        """
        初始化叠加布局
        
        Args:
            width: 输出宽度
            height: 输出高度
            dpi: DPI
            alpha: 叠加透明度（0-1）
        """
        super().__init__(width, height, dpi)
        self._alpha = alpha
    
    def render(
        self,
        images: List[QPixmap],
        labels: Optional[List[str]] = None,
        annotations: Optional[List[Dict[str, Any]]] = None
    ) -> QPixmap:
        """渲染叠加对比"""
        if not images:
            return QPixmap(self._width, self._height)
        
        aligned_images = self._align_images(images)
        
        output = QPixmap(self._width, self._height)
        output.fill(QColor(255, 255, 255))
        
        painter = QPainter(output)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 计算图像尺寸
        image_width = self._width
        image_height = self._height
        
        # 绘制第一个图像（不透明）
        if aligned_images:
            first_img = aligned_images[0].scaled(
                image_width, image_height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self._width - first_img.width()) // 2
            y = (self._height - first_img.height()) // 2
            painter.drawPixmap(x, y, first_img)
        
        # 叠加其他图像
        for img in aligned_images[1:]:
            scaled = img.scaled(
                image_width, image_height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self._width - scaled.width()) // 2
            y = (self._height - scaled.height()) // 2
            
            # 设置透明度
            painter.setOpacity(self._alpha)
            painter.drawPixmap(x, y, scaled)
            painter.setOpacity(1.0)
        
        painter.end()
        
        return output
    
    def get_image_positions(self, images: List[QPixmap]) -> List[Tuple[float, float, float, float]]:
        """获取图像位置（叠加布局中所有图像在同一位置）"""
        if not images:
            return []
        
        aligned_images = self._align_images(images)
        image_width = self._width
        image_height = self._height
        
        positions = []
        for img in aligned_images:
            scaled = img.scaled(
                image_width, image_height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self._width - scaled.width()) // 2
            y = (self._height - scaled.height()) // 2
            positions.append((x, y, scaled.width(), scaled.height()))
        
        return positions

