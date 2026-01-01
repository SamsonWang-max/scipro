"""图像项"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter, QPixmap, QImage

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ImageItem(BaseItem):
    """图像显示项"""
    
    def __init__(self, pixmap: Optional[QPixmap] = None, parent: Optional[QGraphicsItem] = None):
        """初始化图像项"""
        super().__init__(parent)
        
        self._pixmap = pixmap or QPixmap()
        self._rect = QRectF(0, 0, self._pixmap.width(), self._pixmap.height()) if pixmap else QRectF()
    
    def set_pixmap(self, pixmap: QPixmap) -> None:
        """设置图像"""
        self._pixmap = pixmap
        if pixmap:
            self._rect = QRectF(0, 0, pixmap.width(), pixmap.height())
        else:
            self._rect = QRectF()
        self.update()
        self.prepareGeometryChange()
    
    def get_pixmap(self) -> QPixmap:
        """获取图像"""
        return self._pixmap
    
    def set_rect(self, rect: QRectF) -> None:
        """设置显示矩形"""
        self._rect = rect
        self.update()
        self.prepareGeometryChange()
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        return self._rect
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制图像"""
        if not self._pixmap.isNull():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            painter.drawPixmap(self._rect, self._pixmap)

