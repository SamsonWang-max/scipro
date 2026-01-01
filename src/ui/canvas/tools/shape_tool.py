"""形状工具"""
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QGraphicsView

from .base_tool import BaseTool
from ..items.shape_item import ShapeItem, ShapeType
from PyQt6.QtCore import QRectF as QtQRectF


class ShapeTool(BaseTool):
    """形状绘制工具"""
    
    def __init__(self, view: QGraphicsView, shape_type: ShapeType = ShapeType.RECTANGLE):
        """初始化形状工具"""
        super().__init__(view)
        self._shape_type = shape_type
        self._shape_item: ShapeItem = None
        self._draw_start = None
    
    def set_shape_type(self, shape_type: ShapeType) -> None:
        """设置形状类型"""
        self._shape_type = shape_type
    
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
            self._shape_item = ShapeItem(self._shape_type)
            self._shape_item.setPos(scene_pos)
            self._shape_item.set_rect(Qt.QRectF(0, 0, 0, 0))
            scene = self._view.scene()
            scene.addItem(self._shape_item)
            return True
        return False
    
    def mouse_move(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标移动"""
        if self._shape_item and self._draw_start:
            rect = QtQRectF(
                min(self._draw_start.x(), scene_pos.x()),
                min(self._draw_start.y(), scene_pos.y()),
                abs(scene_pos.x() - self._draw_start.x()),
                abs(scene_pos.y() - self._draw_start.y())
            )
            self._shape_item.set_rect(rect)
            return True
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self._shape_item:
                # 如果尺寸太小，删除
                rect = self._shape_item.boundingRect()
                if rect.width() < 5 or rect.height() < 5:
                    scene = self._view.scene()
                    scene.removeItem(self._shape_item)
                else:
                    self.finished.emit()
                self._shape_item = None
                self._draw_start = None
            return True
        return False

