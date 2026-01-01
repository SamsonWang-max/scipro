"""裁剪工具"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool


class CropTool(BaseTool):
    """裁剪工具"""
    
    def __init__(self, view: QGraphicsView):
        """初始化裁剪工具"""
        super().__init__(view)
        self._crop_start = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.CrossCursor)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._crop_start = scene_pos
            # TODO: 显示裁剪框
            return True
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self._crop_start:
                # TODO: 执行裁剪操作
                self.finished.emit()
                self._crop_start = None
            return True
        return False

