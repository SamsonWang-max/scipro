"""标尺"""
from typing import Optional
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QPainter, QPen, QColor, QFont

from src.utils.logger import get_logger

logger = get_logger(__name__)


class HorizontalRuler(QWidget):
    """水平标尺"""
    
    def __init__(self, parent=None):
        """初始化水平标尺"""
        super().__init__(parent)
        self.setFixedHeight(20)
        self._zoom = 1.0
        self._origin = 0
        self._unit = "px"  # px, inch, cm, mm
    
    def set_zoom(self, zoom: float) -> None:
        """设置缩放比例"""
        self._zoom = zoom
        self.update()
    
    def set_origin(self, origin: int) -> None:
        """设置原点"""
        self._origin = origin
        self.update()
    
    def set_unit(self, unit: str) -> None:
        """设置单位"""
        self._unit = unit
        self.update()
    
    def paintEvent(self, event) -> None:
        """绘制标尺"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 背景
        painter.fillRect(self.rect(), QColor(240, 240, 240))
        
        # 边框
        pen = QPen(QColor(180, 180, 180))
        painter.setPen(pen)
        painter.drawLine(0, self.height() - 1, self.width(), self.height() - 1)
        
        # 刻度
        font = QFont("Arial", 8)
        painter.setFont(font)
        
        # 根据单位和缩放计算刻度间距
        if self._unit == "px":
            major_step = 50 * self._zoom
            minor_step = 10 * self._zoom
        elif self._unit == "inch":
            major_step = 72 * self._zoom  # 1 inch = 72 points
            minor_step = 18 * self._zoom
        else:  # cm or mm
            major_step = 28.35 * self._zoom  # 1 cm ≈ 28.35 points
            minor_step = 5.67 * self._zoom
        
        # 绘制刻度
        x = -self._origin * self._zoom
        while x < self.width():
            if x >= 0:
                # 主刻度
                if int(x / major_step) * major_step == x:
                    painter.drawLine(int(x), self.height() - 10, int(x), self.height())
                    value = (x + self._origin * self._zoom) / self._zoom
                    painter.drawText(int(x) + 2, self.height() - 12, f"{int(value)}")
                # 次刻度
                elif int(x / minor_step) * minor_step == x:
                    painter.drawLine(int(x), self.height() - 5, int(x), self.height())
            x += 1


class VerticalRuler(QWidget):
    """垂直标尺"""
    
    def __init__(self, parent=None):
        """初始化垂直标尺"""
        super().__init__(parent)
        self.setFixedWidth(20)
        self._zoom = 1.0
        self._origin = 0
        self._unit = "px"
    
    def set_zoom(self, zoom: float) -> None:
        """设置缩放比例"""
        self._zoom = zoom
        self.update()
    
    def set_origin(self, origin: int) -> None:
        """设置原点"""
        self._origin = origin
        self.update()
    
    def set_unit(self, unit: str) -> None:
        """设置单位"""
        self._unit = unit
        self.update()
    
    def paintEvent(self, event) -> None:
        """绘制标尺"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 背景
        painter.fillRect(self.rect(), QColor(240, 240, 240))
        
        # 边框
        pen = QPen(QColor(180, 180, 180))
        painter.setPen(pen)
        painter.drawLine(self.width() - 1, 0, self.width() - 1, self.height())
        
        # 刻度
        font = QFont("Arial", 8)
        painter.setFont(font)
        
        # 根据单位和缩放计算刻度间距
        if self._unit == "px":
            major_step = 50 * self._zoom
            minor_step = 10 * self._zoom
        elif self._unit == "inch":
            major_step = 72 * self._zoom
            minor_step = 18 * self._zoom
        else:
            major_step = 28.35 * self._zoom
            minor_step = 5.67 * self._zoom
        
        # 绘制刻度
        y = -self._origin * self._zoom
        while y < self.height():
            if y >= 0:
                # 主刻度
                if int(y / major_step) * major_step == y:
                    painter.drawLine(self.width() - 10, int(y), self.width(), int(y))
                    value = (y + self._origin * self._zoom) / self._zoom
                    # 旋转文本
                    painter.save()
                    painter.translate(self.width() - 12, int(y))
                    painter.rotate(-90)
                    painter.drawText(0, 0, f"{int(value)}")
                    painter.restore()
                # 次刻度
                elif int(y / minor_step) * minor_step == y:
                    painter.drawLine(self.width() - 5, int(y), self.width(), int(y))
            y += 1

