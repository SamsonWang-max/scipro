"""网格对比布局"""
from typing import List, Optional, Tuple
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt

from .base_layout import BaseComparisonLayout

from src.utils.logger import get_logger

logger = get_logger(__name__)


class GridLayout(BaseComparisonLayout):
    """网格对比布局（M 方法 × N 样本）"""
    
    def __init__(
        self,
        rows: int = 2,
        cols: int = 3,
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300,
        spacing: int = 20,
        show_labels: bool = True
    ):
        """
        初始化网格布局
        
        Args:
            rows: 行数
            cols: 列数
            width: 输出宽度
            height: 输出高度
            dpi: DPI
            spacing: 间距
            show_labels: 是否显示标签
        """
        super().__init__(width, height, dpi)
        self._rows = rows
        self._cols = cols
        self._spacing = spacing
        self._show_labels = show_labels
    
    def render(
        self,
        images: List[QPixmap],
        labels: Optional[List[str]] = None,
        annotations: Optional[List[Dict[str, Any]]] = None
    ) -> QPixmap:
        """渲染网格对比"""
        if not images:
            return QPixmap(self._width, self._height)
        
        aligned_images = self._align_images(images)
        
        output = QPixmap(self._width, self._height)
        output.fill(QColor(255, 255, 255))
        
        painter = QPainter(output)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 计算每个网格的尺寸
        total_h_spacing = self._spacing * (self._cols - 1)
        total_v_spacing = self._spacing * (self._rows - 1)
        label_height = 30 if self._show_labels else 0
        
        cell_width = (self._width - total_h_spacing) // self._cols
        cell_height = (self._height - total_v_spacing - label_height * self._rows) // self._rows
        
        # 绘制图像
        for idx, img in enumerate(aligned_images):
            row = idx // self._cols
            col = idx % self._cols
            
            if row >= self._rows:
                break
            
            # 计算位置
            x = col * (cell_width + self._spacing)
            y = row * (cell_height + label_height + self._spacing)
            
            # 计算实际绘制尺寸
            img_ratio = img.width() / img.height()
            target_width = min(cell_width, int(cell_height * img_ratio))
            target_height = min(cell_height, int(cell_width / img_ratio))
            
            # 居中
            img_x = x + (cell_width - target_width) // 2
            img_y = y + (cell_height - target_height) // 2
            
            painter.drawPixmap(img_x, img_y, target_width, target_height, img)
            
            # 绘制标签
            if self._show_labels and labels and idx < len(labels):
                painter.setPen(QColor(0, 0, 0))
                font = QFont("Arial", 12)
                painter.setFont(font)
                
                label_text = labels[idx]
                text_rect = painter.fontMetrics().boundingRect(label_text)
                label_x = x + (cell_width - text_rect.width()) // 2
                label_y = y + cell_height + 20
                
                painter.drawText(label_x, label_y, label_text)
        
        painter.end()
        
        return output
    
    def get_image_positions(self, images: List[QPixmap]) -> List[Tuple[float, float, float, float]]:
        """获取图像位置"""
        if not images:
            return []
        
        aligned_images = self._align_images(images)
        total_h_spacing = self._spacing * (self._cols - 1)
        total_v_spacing = self._spacing * (self._rows - 1)
        label_height = 30 if self._show_labels else 0
        
        cell_width = (self._width - total_h_spacing) // self._cols
        cell_height = (self._height - total_v_spacing - label_height * self._rows) // self._rows
        
        positions = []
        
        for idx, img in enumerate(aligned_images):
            row = idx // self._cols
            col = idx % self._cols
            
            if row >= self._rows:
                break
            
            x = col * (cell_width + self._spacing)
            y = row * (cell_height + label_height + self._spacing)
            
            img_ratio = img.width() / img.height()
            target_width = min(cell_width, int(cell_height * img_ratio))
            target_height = min(cell_height, int(cell_width / img_ratio))
            
            img_x = x + (cell_width - target_width) // 2
            img_y = y + (cell_height - target_height) // 2
            
            positions.append((img_x, img_y, target_width, target_height))
        
        return positions

