"""标签项"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter, QFont, QColor, QPen, QBrush

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class LabelItem(BaseItem):
    """标签项（(a), (b), (c) 等）"""
    
    def __init__(self, label: str = "(a)", parent: Optional[QGraphicsItem] = None):
        """初始化标签项"""
        super().__init__(parent)
        
        self._label = label
        self._font = QFont("Arial", 14, QFont.Weight.Bold)
        self._color = QColor(0, 0, 0)
        self._background_color = QColor(255, 255, 255, 200)
        self._show_background = True
        
        self._update_size()
    
    def set_label(self, label: str) -> None:
        """设置标签文本"""
        self._label = label
        self._update_size()
        self.update()
        self.prepareGeometryChange()
    
    def get_label(self) -> str:
        """获取标签文本"""
        return self._label
    
    def set_font(self, font: QFont) -> None:
        """设置字体"""
        self._font = font
        self._update_size()
        self.update()
        self.prepareGeometryChange()
    
    def set_color(self, color: QColor) -> None:
        """设置颜色"""
        self._color = color
        self.update()
    
    def set_background(self, show: bool, color: Optional[QColor] = None) -> None:
        """设置背景"""
        self._show_background = show
        if color:
            self._background_color = color
        self.update()
    
    def _update_size(self) -> None:
        """更新尺寸"""
        from PyQt6.QtGui import QFontMetrics
        metrics = QFontMetrics(self._font)
        self._size = metrics.size(Qt.TextFlag.TextSingleLine, self._label)
        # 添加一些内边距
        self._rect = QRectF(0, 0, self._size.width() + 8, self._size.height() + 4)
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        return self._rect
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制标签"""
        # 背景
        if self._show_background:
            painter.setBrush(QBrush(self._background_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(self._rect)
        
        # 文本
        painter.setFont(self._font)
        painter.setPen(QPen(self._color))
        painter.drawText(self._rect, Qt.AlignmentFlag.AlignCenter, self._label)

