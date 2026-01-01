"""箭头工具"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool
from ..items.arrow_item import ArrowItem


class ArrowTool(BaseTool):
    """箭头绘制工具"""
    
    def __init__(self, view: QGraphicsView):
        """初始化箭头工具"""
        super().__init__(view)
        self._arrow_item: ArrowItem = None
        self._draw_start = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.CrossCursor)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._draw_start = scene_pos
            self._arrow_item = ArrowItem(scene_pos, scene_pos)
            scene = self._view.scene()
            scene.addItem(self._arrow_item)
            return True
        return False
    
    def mouse_move(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标移动"""
        if self._arrow_item and self._draw_start:
            self._arrow_item.set_end(scene_pos)
            return True
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self._arrow_item:
                self.finished.emit()
                self._arrow_item = None
                self._draw_start = None
            return True
        return False

