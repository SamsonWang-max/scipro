"""
画布组件
Canvas Widget

用于显示和编辑图表的画布区域
"""

from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QScrollArea, QFrame,
)
from PyQt6.QtCore import Qt, pyqtSignal, QPoint
from PyQt6.QtGui import QPainter, QColor, QPen, QWheelEvent, QMouseEvent

from src.core.render_engine import RenderEngine, RenderContext


class CanvasWidget(QWidget):
    """
    画布组件
    
    提供图表显示、缩放、平移等功能
    """
    
    # 信号
    zoom_changed = pyqtSignal(float)  # 缩放比例变化
    cursor_moved = pyqtSignal(float, float)  # 光标移动
    selection_changed = pyqtSignal(object)  # 选择变化
    
    def __init__(
        self, 
        render_engine: RenderEngine,
        parent: Optional[QWidget] = None
    ):
        """
        初始化画布
        
        Args:
            render_engine: 渲染引擎
            parent: 父组件
        """
        super().__init__(parent)
        
        self._render_engine = render_engine
        self._render_context: Optional[RenderContext] = None
        
        # 视图状态
        self._zoom = 1.0
        self._min_zoom = 0.1
        self._max_zoom = 10.0
        self._pan_offset = QPoint(0, 0)
        self._is_panning = False
        self._last_mouse_pos = QPoint()
        
        # 网格设置
        self._grid_visible = True
        self._grid_size = 20
        self._grid_color = QColor(230, 230, 230)
        
        self._init_ui()
        
    def _init_ui(self) -> None:
        """初始化 UI"""
        self.setMinimumSize(400, 300)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        
        # 设置背景
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(self.backgroundRole(), Qt.GlobalColor.white)
        self.setPalette(palette)
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
    def set_render_context(self, context: RenderContext) -> None:
        """设置渲染上下文"""
        self._render_context = context
        
        # 如果有画布，添加到布局
        if context.canvas:
            layout = self.layout()
            # 清除现有组件
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            layout.addWidget(context.canvas)
            
    @property
    def zoom(self) -> float:
        """获取当前缩放比例"""
        return self._zoom
        
    @zoom.setter
    def zoom(self, value: float) -> None:
        """设置缩放比例"""
        value = max(self._min_zoom, min(self._max_zoom, value))
        if value != self._zoom:
            self._zoom = value
            self.zoom_changed.emit(value)
            self.update()
            
    def zoom_in(self, factor: float = 1.2) -> None:
        """放大"""
        self.zoom *= factor
        
    def zoom_out(self, factor: float = 1.2) -> None:
        """缩小"""
        self.zoom /= factor
        
    def zoom_fit(self) -> None:
        """适应窗口"""
        self.zoom = 1.0
        self._pan_offset = QPoint(0, 0)
        self.update()
        
    def zoom_100(self) -> None:
        """100% 缩放"""
        self.zoom = 1.0
        
    @property
    def grid_visible(self) -> bool:
        """获取网格可见性"""
        return self._grid_visible
        
    @grid_visible.setter
    def grid_visible(self, visible: bool) -> None:
        """设置网格可见性"""
        self._grid_visible = visible
        self.update()
        
    def paintEvent(self, event) -> None:
        """绘制事件"""
        super().paintEvent(event)
        
        if self._grid_visible and self._render_context is None:
            self._draw_grid()
            
    def _draw_grid(self) -> None:
        """绘制网格"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        pen = QPen(self._grid_color)
        pen.setWidth(1)
        painter.setPen(pen)
        
        # 计算网格间距
        grid_size = int(self._grid_size * self._zoom)
        if grid_size < 10:
            grid_size = 10
            
        # 绘制垂直线
        x = self._pan_offset.x() % grid_size
        while x < self.width():
            painter.drawLine(x, 0, x, self.height())
            x += grid_size
            
        # 绘制水平线
        y = self._pan_offset.y() % grid_size
        while y < self.height():
            painter.drawLine(0, y, self.width(), y)
            y += grid_size
            
        painter.end()
        
    def wheelEvent(self, event: QWheelEvent) -> None:
        """鼠标滚轮事件"""
        delta = event.angleDelta().y()
        
        if delta > 0:
            self.zoom_in(1.1)
        else:
            self.zoom_out(1.1)
            
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """鼠标按下事件"""
        if event.button() == Qt.MouseButton.MiddleButton:
            self._is_panning = True
            self._last_mouse_pos = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            
        super().mousePressEvent(event)
        
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """鼠标移动事件"""
        if self._is_panning:
            delta = event.pos() - self._last_mouse_pos
            self._pan_offset += delta
            self._last_mouse_pos = event.pos()
            self.update()
        else:
            # 发送光标位置
            pos = event.pos()
            # 转换为画布坐标
            x = (pos.x() - self._pan_offset.x()) / self._zoom
            y = (pos.y() - self._pan_offset.y()) / self._zoom
            self.cursor_moved.emit(x, y)
            
        super().mouseMoveEvent(event)
        
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """鼠标释放事件"""
        if event.button() == Qt.MouseButton.MiddleButton:
            self._is_panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            
        super().mouseReleaseEvent(event)

