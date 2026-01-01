"""平移工具"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool


class PanTool(BaseTool):
    """画布平移工具"""
    
    def __init__(self, view: QGraphicsView):
        """初始化平移工具"""
        super().__init__(view)
        self._pan_start = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.OpenHandCursor)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._pan_start = event.pos()
            self._view.setCursor(Qt.CursorShape.ClosedHandCursor)
            return True
        return False
    
    def mouse_move(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标移动"""
        if self._pan_start is not None:
            delta = event.pos() - self._pan_start
            h_bar = self._view.horizontalScrollBar()
            v_bar = self._view.verticalScrollBar()
            h_bar.setValue(h_bar.value() - int(delta.x()))
            v_bar.setValue(v_bar.value() - int(delta.y()))
            self._pan_start = event.pos()
            return True
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._pan_start = None
            self._view.setCursor(Qt.CursorShape.OpenHandCursor)
            return True
        return False

