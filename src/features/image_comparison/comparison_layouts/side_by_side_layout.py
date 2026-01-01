"""左右对比布局"""
from typing import List, Optional, Tuple
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt

from .base_layout import BaseComparisonLayout

from src.utils.logger import get_logger

logger = get_logger(__name__)


class SideBySideLayout(BaseComparisonLayout):
    """左右对比布局"""
    
    def __init__(
        self,
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300,
        spacing: int = 20,
        show_labels: bool = True
    ):
        """
        初始化左右对比布局
        
        Args:
            width: 输出宽度
            height: 输出高度
            dpi: DPI
            spacing: 图像间距
            show_labels: 是否显示标签
        """
        super().__init__(width, height, dpi)
        self._spacing = spacing
        self._show_labels = show_labels
    
    def render(
        self,
        images: List[QPixmap],
        labels: Optional[List[str]] = None,
        annotations: Optional[List[Dict[str, Any]]] = None
    ) -> QPixmap:
        """渲染左右对比"""
        if not images:
            return QPixmap(self._width, self._height)
        
        # 对齐图像
        aligned_images = self._align_images(images)
        
        # 创建输出图像
        output = QPixmap(self._width, self._height)
        output.fill(QColor(255, 255, 255))
        
        painter = QPainter(output)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 计算每个图像的尺寸和位置
        num_images = len(aligned_images)
        total_spacing = self._spacing * (num_images - 1)
        image_width = (self._width - total_spacing) // num_images
        image_height = self._height - (50 if self._show_labels else 0)  # 为标签预留空间
        
        # 绘制图像
        current_x = 0
        for i, img in enumerate(aligned_images):
            # 计算实际绘制尺寸（保持宽高比）
            img_ratio = img.width() / img.height()
            target_width = min(image_width, int(image_height * img_ratio))
            target_height = min(image_height, int(image_width / img_ratio))
            
            # 居中
            x = current_x + (image_width - target_width) // 2
            y = (self._height - target_height) // 2
            
            # 绘制图像
            painter.drawPixmap(x, y, target_width, target_height, img)
            
            # 绘制标签
            if self._show_labels and labels and i < len(labels):
                painter.setPen(QColor(0, 0, 0))
                font = QFont("Arial", 14)
                painter.setFont(font)
                
                label_text = labels[i]
                text_rect = painter.fontMetrics().boundingRect(label_text)
                label_x = current_x + (image_width - text_rect.width()) // 2
                label_y = self._height - 20
                
                painter.drawText(label_x, label_y, label_text)
            
            current_x += image_width + self._spacing
        
        painter.end()
        
        return output
    
    def get_image_positions(self, images: List[QPixmap]) -> List[Tuple[float, float, float, float]]:
        """获取图像位置"""
        if not images:
            return []
        
        aligned_images = self._align_images(images)
        num_images = len(aligned_images)
        total_spacing = self._spacing * (num_images - 1)
        image_width = (self._width - total_spacing) // num_images
        image_height = self._height - (50 if self._show_labels else 0)
        
        positions = []
        current_x = 0
        
        for img in aligned_images:
            img_ratio = img.width() / img.height()
            target_width = min(image_width, int(image_height * img_ratio))
            target_height = min(image_height, int(image_width / img_ratio))
            
            x = current_x + (image_width - target_width) // 2
            y = (self._height - target_height) // 2
            
            positions.append((x, y, target_width, target_height))
            current_x += image_width + self._spacing
        
        return positions

