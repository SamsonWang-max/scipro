"""图表项"""
from typing import Optional
import numpy as np
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter, QPixmap, QImage

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChartItem(BaseItem):
    """图表显示项（嵌入 Matplotlib Figure）"""
    
    def __init__(self, figure=None, parent: Optional[QGraphicsItem] = None):
        """初始化图表项"""
        super().__init__(parent)
        
        self._figure = figure
        self._pixmap: Optional[QPixmap] = None
        self._rect = QRectF(0, 0, 400, 300)
        
        if figure:
            self._update_pixmap()
    
    def set_figure(self, figure) -> None:
        """设置 Matplotlib Figure"""
        self._figure = figure
        self._update_pixmap()
        self.update()
        self.prepareGeometryChange()
    
    def get_figure(self):
        """获取 Matplotlib Figure"""
        return self._figure
    
    def set_rect(self, rect: QRectF) -> None:
        """设置显示矩形"""
        self._rect = rect
        if self._figure:
            self._update_pixmap()
        self.update()
        self.prepareGeometryChange()
    
    def _update_pixmap(self) -> None:
        """更新像素图"""
        if not self._figure:
            return
        
        try:
            import matplotlib
            matplotlib.use('Agg')
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            from io import BytesIO
            
            # 设置图表尺寸
            width_inch = self._rect.width() / 96.0  # 假设 96 DPI
            height_inch = self._rect.height() / 96.0
            self._figure.set_size_inches(width_inch, height_inch)
            self._figure.set_dpi(96.0)
            
            # 渲染到缓冲区
            buf = BytesIO()
            self._figure.savefig(buf, format='png', dpi=96, bbox_inches='tight')
            buf.seek(0)
            
            # 转换为 QPixmap
            image = QImage()
            image.loadFromData(buf.read())
            self._pixmap = QPixmap.fromImage(image)
            
        except ImportError:
            logger.warning("Matplotlib 不可用，无法渲染图表")
            self._pixmap = QPixmap()
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        return self._rect
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制图表"""
        if self._pixmap and not self._pixmap.isNull():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            painter.drawPixmap(self._rect, self._pixmap)

