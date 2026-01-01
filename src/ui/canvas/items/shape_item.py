"""形状项"""
from typing import Optional, List
from enum import Enum
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF, Qt, QPointF
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QPainterPath

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ShapeType(Enum):
    """形状类型"""
    RECTANGLE = "rectangle"
    CIRCLE = "circle"
    ELLIPSE = "ellipse"
    POLYGON = "polygon"


class ShapeItem(BaseItem):
    """形状项（矩形、圆形、多边形）"""
    
    def __init__(self, shape_type: ShapeType = ShapeType.RECTANGLE, parent: Optional[QGraphicsItem] = None):
        """初始化形状项"""
        super().__init__(parent)
        
        self._shape_type = shape_type
        self._rect = QRectF(0, 0, 100, 100)
        self._points: list[QPointF] = []  # 用于多边形
        
        # 样式
        self._fill_color = QColor(255, 255, 255, 100)
        self._stroke_color = QColor(0, 0, 0)
        self._stroke_width = 2.0
        self._fill_enabled = True
    
    def set_shape_type(self, shape_type: ShapeType) -> None:
        """设置形状类型"""
        self._shape_type = shape_type
        self.update()
        self.prepareGeometryChange()
    
    def set_rect(self, rect: QRectF) -> None:
        """设置矩形"""
        self._rect = rect
        self.update()
        self.prepareGeometryChange()
    
    def set_points(self, points: List[QPointF]) -> None:
        """设置点（用于多边形）"""
        self._points = points
        if points:
            # 计算边界矩形
            min_x = min(p.x() for p in points)
            min_y = min(p.y() for p in points)
            max_x = max(p.x() for p in points)
            max_y = max(p.y() for p in points)
            self._rect = QRectF(min_x, min_y, max_x - min_x, max_y - min_y)
        self.update()
        self.prepareGeometryChange()
    
    def set_fill_color(self, color: QColor) -> None:
        """设置填充颜色"""
        self._fill_color = color
        self.update()
    
    def set_stroke_color(self, color: QColor) -> None:
        """设置描边颜色"""
        self._stroke_color = color
        self.update()
    
    def set_stroke_width(self, width: float) -> None:
        """设置描边宽度"""
        self._stroke_width = width
        self.update()
        self.prepareGeometryChange()
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        margin = self._stroke_width / 2
        return self._rect.adjusted(-margin, -margin, margin, margin)
    
    def shape(self) -> QPainterPath:
        """形状路径"""
        path = QPainterPath()
        
        if self._shape_type == ShapeType.RECTANGLE:
            path.addRect(self._rect)
        elif self._shape_type == ShapeType.CIRCLE:
            # 圆形（使用较小的尺寸作为半径）
            radius = min(self._rect.width(), self._rect.height()) / 2
            center = self._rect.center()
            path.addEllipse(center, radius, radius)
        elif self._shape_type == ShapeType.ELLIPSE:
            path.addEllipse(self._rect)
        elif self._shape_type == ShapeType.POLYGON:
            if len(self._points) >= 3:
                path.moveTo(self._points[0])
                for point in self._points[1:]:
                    path.lineTo(point)
                path.closeSubpath()
        
        return path
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制形状"""
        path = self.shape()
        
        # 填充
        if self._fill_enabled:
            painter.setBrush(QBrush(self._fill_color))
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)
        
        # 描边
        pen = QPen(self._stroke_color)
        pen.setWidthF(self._stroke_width)
        painter.setPen(pen)
        
        painter.drawPath(path)

