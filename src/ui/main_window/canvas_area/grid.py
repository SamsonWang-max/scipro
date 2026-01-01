"""网格覆盖层"""
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class GridOverlay(QWidget):
    """网格覆盖层"""
    
    def __init__(self, parent=None):
        """初始化网格"""
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._grid_size = 20
        self._grid_visible = True
        self._grid_color = QColor(200, 200, 200, 100)
    
    def set_grid_size(self, size: int) -> None:
        """设置网格大小"""
        self._grid_size = size
        self.update()
    
    def set_grid_visible(self, visible: bool) -> None:
        """设置网格可见性"""
        self._grid_visible = visible
        self.setVisible(visible)
    
    def set_grid_color(self, color: QColor) -> None:
        """设置网格颜色"""
        self._grid_color = color
        self.update()
    
    def paintEvent(self, event) -> None:
        """绘制网格"""
        if not self._grid_visible:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        pen = QPen(self._grid_color)
        pen.setWidth(1)
        painter.setPen(pen)
        
        width = self.width()
        height = self.height()
        
        # 绘制垂直线
        x = 0
        while x < width:
            painter.drawLine(int(x), 0, int(x), height)
            x += self._grid_size
        
        # 绘制水平线
        y = 0
        while y < height:
            painter.drawLine(0, int(y), width, int(y))
            y += self._grid_size

