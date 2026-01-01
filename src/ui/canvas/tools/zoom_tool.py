"""缩放工具"""
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QMouseEvent, QWheelEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool


class ZoomTool(BaseTool):
    """区域缩放工具"""
    
    def __init__(self, view: QGraphicsView):
        """初始化缩放工具"""
        super().__init__(view)
        self._zoom_start = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.CrossCursor)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._zoom_start = scene_pos
            return True
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton and self._zoom_start:
            # 计算缩放区域
            rect = QRectF(self._zoom_start, scene_pos).normalized()
            if rect.width() > 10 and rect.height() > 10:  # 最小区域
                # 缩放到区域
                if isinstance(self._view, type(self._view)):  # CanvasView
                    self._view.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
            self._zoom_start = None
            return True
        return False
    
    def wheel(self, event: QWheelEvent, scene_pos: QPointF) -> bool:
        """滚轮缩放"""
        delta = event.angleDelta().y()
        if delta > 0:
            if hasattr(self._view, 'zoom_in'):
                self._view.zoom_in()
        else:
            if hasattr(self._view, 'zoom_out'):
                self._view.zoom_out()
        return True

