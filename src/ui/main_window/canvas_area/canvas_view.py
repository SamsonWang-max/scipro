"""画布视图"""
from typing import Optional
from PyQt6.QtWidgets import QWidget, QScrollArea
from PyQt6.QtCore import Qt, QPoint, pyqtSignal, QRectF
from PyQt6.QtGui import QPainter, QWheelEvent, QMouseEvent

from src.utils.logger import get_logger

logger = get_logger(__name__)


class CanvasView(QScrollArea):
    """画布视图（可缩放、可平移）"""
    
    # 信号
    mouse_moved = pyqtSignal(float, float)  # x, y
    zoom_changed = pyqtSignal(float)  # zoom
    
    def __init__(self, canvas_widget: QWidget, parent=None):
        """
        初始化画布视图
        
        Args:
            canvas_widget: 画布部件
            parent: 父部件
        """
        super().__init__(parent)
        self.setWidget(canvas_widget)
        self.setWidgetResizable(False)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self._zoom = 1.0
        self._min_zoom = 0.1
        self._max_zoom = 10.0
        self._zoom_step = 0.1
        
        self._pan_start = QPoint()
        self._panning = False
        
        self._update_zoom()
    
    def set_zoom(self, zoom: float) -> None:
        """设置缩放比例"""
        self._zoom = max(self._min_zoom, min(self._max_zoom, zoom))
        self._update_zoom()
        self.zoom_changed.emit(self._zoom)
    
    def zoom_in(self) -> None:
        """放大"""
        self.set_zoom(self._zoom + self._zoom_step)
    
    def zoom_out(self) -> None:
        """缩小"""
        self.set_zoom(self._zoom - self._zoom_step)
    
    def zoom_fit(self) -> None:
        """适应窗口"""
        # TODO: 实现适应窗口逻辑
        self.set_zoom(1.0)
    
    def zoom_100(self) -> None:
        """100% 缩放"""
        self.set_zoom(1.0)
    
    @property
    def zoom(self) -> float:
        """当前缩放比例"""
        return self._zoom
    
    def _update_zoom(self) -> None:
        """更新缩放"""
        widget = self.widget()
        if widget:
            size = widget.size()
            scaled_width = int(size.width() * self._zoom)
            scaled_height = int(size.height() * self._zoom)
            widget.resize(scaled_width, scaled_height)
    
    def wheelEvent(self, event: QWheelEvent) -> None:
        """鼠标滚轮事件"""
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            # Ctrl + 滚轮：缩放
            delta = event.angleDelta().y()
            if delta > 0:
                self.zoom_in()
            else:
                self.zoom_out()
        else:
            # 普通滚轮：滚动
            super().wheelEvent(event)
    
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """鼠标按下事件"""
        if event.button() == Qt.MouseButton.MiddleButton:
            # 中键：平移
            self._pan_start = event.position().toPoint()
            self._panning = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        else:
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """鼠标移动事件"""
        if self._panning:
            # 平移
            delta = event.position().toPoint() - self._pan_start
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - delta.x()
            )
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - delta.y()
            )
            self._pan_start = event.position().toPoint()
        
        # 计算画布坐标
        widget = self.widget()
        if widget:
            viewport_pos = self.viewport().mapFromGlobal(event.globalPosition().toPoint())
            widget_pos = widget.mapFrom(self.viewport(), viewport_pos)
            canvas_x = widget_pos.x() / self._zoom if self._zoom > 0 else 0
            canvas_y = widget_pos.y() / self._zoom if self._zoom > 0 else 0
            self.mouse_moved.emit(canvas_x, canvas_y)
        
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """鼠标释放事件"""
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            super().mouseReleaseEvent(event)

