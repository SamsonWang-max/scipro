"""测量工具"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool


class MeasureTool(BaseTool):
    """测量工具"""
    
    def __init__(self, view: QGraphicsView):
        """初始化测量工具"""
        super().__init__(view)
        self._measure_start = None
        self._measure_line = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.CrossCursor)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
        self._clear_measure_line()
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._measure_start = scene_pos
            # TODO: 创建测量线
            return True
        return False
    
    def mouse_move(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标移动"""
        if self._measure_start:
            # TODO: 更新测量线并显示距离
            return True
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self._measure_start:
                # TODO: 完成测量，显示结果
                self._clear_measure_line()
                self._measure_start = None
                self.finished.emit()
            return True
        return False
    
    def _clear_measure_line(self) -> None:
        """清除测量线"""
        if self._measure_line:
            scene = self._view.scene()
            scene.removeItem(self._measure_line)
            self._measure_line = None

