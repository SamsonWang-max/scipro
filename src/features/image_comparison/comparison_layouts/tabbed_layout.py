"""标签页切换布局（用于 UI，不用于静态渲染）"""
from typing import List, Optional, Tuple
from PyQt6.QtWidgets import QWidget, QTabWidget, QLabel
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from .base_layout import BaseComparisonLayout

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TabbedLayout(BaseComparisonLayout):
    """标签页切换布局（主要用于交互式 UI）"""
    
    def __init__(
        self,
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300
    ):
        """初始化标签页布局"""
        super().__init__(width, height, dpi)
        self._current_tab = 0
    
    def render(
        self,
        images: List[QPixmap],
        labels: Optional[List[str]] = None,
        annotations: Optional[List[Dict[str, Any]]] = None
    ) -> QPixmap:
        """渲染当前标签页的图像"""
        if not images:
            return QPixmap(self._width, self._height)
        
        # 返回当前标签页的图像
        idx = min(self._current_tab, len(images) - 1)
        return images[idx].scaled(
            self._width, self._height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
    
    def get_image_positions(self, images: List[QPixmap]) -> List[Tuple[float, float, float, float]]:
        """获取当前标签页图像位置"""
        if not images:
            return []
        
        idx = min(self._current_tab, len(images) - 1)
        img = images[idx]
        scaled = img.scaled(
            self._width, self._height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        x = (self._width - scaled.width()) // 2
        y = (self._height - scaled.height()) // 2
        return [(x, y, scaled.width(), scaled.height())]
    
    def create_tab_widget(self, images: List[QPixmap], labels: Optional[List[str]] = None) -> QTabWidget:
        """创建标签页控件（用于 UI）"""
        from PyQt6.QtWidgets import QLabel
        
        widget = QTabWidget()
        
        for i, img in enumerate(images):
            label_widget = QLabel()
            label_widget.setPixmap(img)
            label_widget.setScaledContents(True)
            
            tab_label = labels[i] if labels and i < len(labels) else f"Image {i+1}"
            widget.addTab(label_widget, tab_label)
        
        return widget
    
    def set_current_tab(self, index: int) -> None:
        """设置当前标签页"""
        self._current_tab = index

