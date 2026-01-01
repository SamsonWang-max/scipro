"""箭头项"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF, Qt, QPointF, QLineF
from PyQt6.QtGui import QPainter, QPen, QColor, QPainterPath, QPolygonF

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ArrowItem(BaseItem):
    """箭头/连接线项"""
    
    def __init__(self, start: QPointF = None, end: QPointF = None, parent: Optional[QGraphicsItem] = None):
        """初始化箭头项"""
        super().__init__(parent)
        
        self._start = start or QPointF(0, 0)
        self._end = end or QPointF(100, 100)
        
        # 样式
        self._stroke_color = QColor(0, 0, 0)
        self._stroke_width = 2.0
        self._arrow_size = 10.0
        self._arrow_style = "filled"  # "filled", "open", "none"
        
        self._update_bounding_rect()
    
    def set_start(self, point: QPointF) -> None:
        """设置起点"""
        self._start = point
        self._update_bounding_rect()
        self.update()
        self.prepareGeometryChange()
    
    def set_end(self, point: QPointF) -> None:
        """设置终点"""
        self._end = point
        self._update_bounding_rect()
        self.update()
        self.prepareGeometryChange()
    
    def set_line(self, start: QPointF, end: QPointF) -> None:
        """设置线段"""
        self._start = start
        self._end = end
        self._update_bounding_rect()
        self.update()
        self.prepareGeometryChange()
    
    def set_stroke_color(self, color: QColor) -> None:
        """设置颜色"""
        self._stroke_color = color
        self.update()
    
    def set_stroke_width(self, width: float) -> None:
        """设置宽度"""
        self._stroke_width = width
        self._update_bounding_rect()
        self.update()
        self.prepareGeometryChange()
    
    def set_arrow_size(self, size: float) -> None:
        """设置箭头大小"""
        self._arrow_size = size
        self._update_bounding_rect()
        self.update()
        self.prepareGeometryChange()
    
    def _update_bounding_rect(self) -> None:
        """更新边界矩形"""
        margin = max(self._stroke_width / 2, self._arrow_size)
        rect = QRectF(self._start, self._end).normalized()
        self._rect = rect.adjusted(-margin, -margin, margin, margin)
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        return self._rect
    
    def shape(self) -> QPainterPath:
        """形状路径"""
        path = QPainterPath()
        
        # 主线
        line = QLineF(self._start, self._end)
        path.moveTo(self._start)
        path.lineTo(self._end)
        
        # 箭头（如果启用）
        if self._arrow_style != "none":
            arrow_path = self._create_arrow_head(line)
            path.addPath(arrow_path)
        
        # 添加描边宽度（用于点击检测）
        from PyQt6.QtGui import QPainterPathStroker
        pen = QPen(self._stroke_color, self._stroke_width)
        stroker = QPainterPathStroker(pen)
        stroke_path = stroker.createStroke(path)
        path.addPath(stroke_path)
        
        return path
    
    def _create_arrow_head(self, line: QLineF) -> QPainterPath:
        """创建箭头头部"""
        path = QPainterPath()
        
        angle = line.angle()  # 角度（度）
        length = line.length()
        
        if length == 0:
            return path
        
        # 箭头指向终点
        arrow_end = self._end
        
        # 计算箭头两边的点
        angle1 = angle + 180 - 30  # 左箭头线
        angle2 = angle + 180 + 30  # 右箭头线
        
        import math
        rad1 = math.radians(angle1)
        rad2 = math.radians(angle2)
        
        arrow_p1 = arrow_end + QPointF(
            self._arrow_size * math.cos(rad1),
            -self._arrow_size * math.sin(rad1)  # Y轴向下
        )
        arrow_p2 = arrow_end + QPointF(
            self._arrow_size * math.cos(rad2),
            -self._arrow_size * math.sin(rad2)
        )
        
        if self._arrow_style == "filled":
            # 填充箭头
            polygon = QPolygonF([arrow_end, arrow_p1, arrow_p2])
            path.addPolygon(polygon)
        else:
            # 开放箭头
            path.moveTo(arrow_end)
            path.lineTo(arrow_p1)
            path.moveTo(arrow_end)
            path.lineTo(arrow_p2)
        
        return path
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制箭头"""
        pen = QPen(self._stroke_color)
        pen.setWidthF(self._stroke_width)
        painter.setPen(pen)
        
        # 绘制主线
        painter.drawLine(self._start, self._end)
        
        # 绘制箭头
        if self._arrow_style != "none":
            line = QLineF(self._start, self._end)
            arrow_path = self._create_arrow_head(line)
            
            if self._arrow_style == "filled":
                painter.setBrush(self._stroke_color)
                painter.drawPath(arrow_path)
            else:
                painter.drawPath(arrow_path)

