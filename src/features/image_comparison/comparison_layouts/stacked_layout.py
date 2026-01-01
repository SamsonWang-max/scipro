"""上下对比布局"""
from typing import List, Optional, Tuple
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt

from .base_layout import BaseComparisonLayout

from src.utils.logger import get_logger

logger = get_logger(__name__)


class StackedLayout(BaseComparisonLayout):
    """上下对比布局"""
    
    def __init__(
        self,
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300,
        spacing: int = 20,
        show_labels: bool = True
    ):
        """初始化上下对比布局"""
        super().__init__(width, height, dpi)
        self._spacing = spacing
        self._show_labels = show_labels
    
    def render(
        self,
        images: List[QPixmap],
        labels: Optional[List[str]] = None,
        annotations: Optional[List[Dict[str, Any]]] = None
    ) -> QPixmap:
        """渲染上下对比"""
        if not images:
            return QPixmap(self._width, self._height)
        
        aligned_images = self._align_images(images)
        
        output = QPixmap(self._width, self._height)
        output.fill(QColor(255, 255, 255))
        
        painter = QPainter(output)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 计算每个图像的尺寸和位置
        num_images = len(aligned_images)
        total_spacing = self._spacing * (num_images - 1)
        image_height = (self._height - total_spacing) // num_images
        image_width = self._width - (150 if self._show_labels else 0)  # 为标签预留空间
        
        # 绘制图像
        current_y = 0
        for i, img in enumerate(aligned_images):
            img_ratio = img.width() / img.height()
            target_width = min(image_width, int(image_height * img_ratio))
            target_height = min(image_height, int(image_width / img_ratio))
            
            x = (self._width - target_width) // 2
            y = current_y + (image_height - target_height) // 2
            
            painter.drawPixmap(x, y, target_width, target_height, img)
            
            # 绘制标签
            if self._show_labels and labels and i < len(labels):
                painter.setPen(QColor(0, 0, 0))
                font = QFont("Arial", 14)
                painter.setFont(font)
                
                label_text = labels[i]
                label_x = 20
                label_y = current_y + image_height // 2
                
                painter.drawText(label_x, label_y, label_text)
            
            current_y += image_height + self._spacing
        
        painter.end()
        
        return output
    
    def get_image_positions(self, images: List[QPixmap]) -> List[Tuple[float, float, float, float]]:
        """获取图像位置"""
        if not images:
            return []
        
        aligned_images = self._align_images(images)
        num_images = len(aligned_images)
        total_spacing = self._spacing * (num_images - 1)
        image_height = (self._height - total_spacing) // num_images
        image_width = self._width - (150 if self._show_labels else 0)
        
        positions = []
        current_y = 0
        
        for img in aligned_images:
            img_ratio = img.width() / img.height()
            target_width = min(image_width, int(image_height * img_ratio))
            target_height = min(image_height, int(image_width / img_ratio))
            
            x = (self._width - target_width) // 2
            y = current_y + (image_height - target_height) // 2
            
            positions.append((x, y, target_width, target_height))
            current_y += image_height + self._spacing
        
        return positions

