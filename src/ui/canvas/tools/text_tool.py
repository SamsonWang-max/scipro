"""文本工具"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool
from ..items.text_item import TextItem


class TextTool(BaseTool):
    """文本添加工具"""
    
    def __init__(self, view: QGraphicsView):
        """初始化文本工具"""
        super().__init__(view)
        self._text_item: TextItem = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.IBeamCursor)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            # 创建文本项
            self._text_item = TextItem("文本")
            self._text_item.setPos(scene_pos)
            scene = self._view.scene()
            scene.addItem(self._text_item)
            
            # TODO: 打开文本编辑对话框或内联编辑
            
            self.finished.emit()
            return True
        return False

