"""选择工具"""
from typing import Optional
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QMouseEvent, QKeyEvent, QPainter, QPen, QColor
from PyQt6.QtWidgets import QGraphicsView, QGraphicsRectItem

from .base_tool import BaseTool
from ..selection_manager import SelectionManager
from ..items.base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class SelectTool(BaseTool):
    """选择工具（选择、移动、变换）"""
    
    def __init__(self, view: QGraphicsView, selection_manager: SelectionManager):
        """初始化选择工具"""
        super().__init__(view)
        self._selection_manager = selection_manager
        self._drag_start = None
        self._selection_rect_item: Optional[QGraphicsRectItem] = None
        self._dragging = False
        self._transform_handle: Optional[int] = None
    
    def on_activate(self) -> None:
        """激活工具"""
        self._view.setCursor(Qt.CursorShape.ArrowCursor)
        self._view.setDragMode(QGraphicsView.DragMode.NoDrag)
    
    def on_deactivate(self) -> None:
        """停用工具"""
        self._clear_selection_rect()
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标按下"""
        if event.button() != Qt.MouseButton.LeftButton:
            return False
        
        # 获取点击的项
        items = self._view.items(event.pos())
        clicked_item = None
        
        for item in items:
            if isinstance(item, BaseItem):
                clicked_item = item
                break
        
        modifiers = event.modifiers()
        
        # Shift/Ctrl: 多选
        if modifiers & (Qt.KeyboardModifier.ShiftModifier | Qt.KeyboardModifier.ControlModifier):
            if clicked_item:
                self._selection_manager.toggle_selection(clicked_item)
            return True
        
        # 检查是否点击了选中项的控制点
        if clicked_item and self._selection_manager.is_selected(clicked_item):
            handle = clicked_item.get_handle_at(clicked_item.mapFromScene(scene_pos))
            if handle is not None:
                self._transform_handle = handle
                self._drag_start = scene_pos
                return True
        
        # 开始框选或移动
        if clicked_item:
            if not self._selection_manager.is_selected(clicked_item):
                self._selection_manager.select_item(clicked_item)
        else:
            # 开始框选
            self._drag_start = scene_pos
            self._start_selection_rect(scene_pos)
            return True
        
        # 开始移动选中项
        if self._selection_manager.has_selection():
            self._dragging = True
            self._drag_start = scene_pos
            return True
        
        return False
    
    def mouse_move(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标移动"""
        if self._selection_rect_item:
            # 更新框选矩形
            if self._drag_start:
                rect = QRectF(self._drag_start, scene_pos).normalized()
                self._selection_rect_item.setRect(rect)
            return True
        
        if self._transform_handle is not None:
            # 变换操作
            if self._drag_start:
                self._handle_transform(scene_pos)
            return True
        
        if self._dragging and self._drag_start:
            # 移动选中项
            delta = scene_pos - self._drag_start
            for item in self._selection_manager.get_selected_items():
                item.setPos(item.pos() + delta)
            self._drag_start = scene_pos
            return True
        
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放"""
        if self._selection_rect_item:
            # 完成框选
            if self._drag_start:
                rect = QRectF(self._drag_start, scene_pos).normalized()
                self._selection_manager.select_rect(rect, add=event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            self._clear_selection_rect()
            self._drag_start = None
            return True
        
        if self._transform_handle is not None:
            self._transform_handle = None
            self._drag_start = None
            return True
        
        if self._dragging:
            self._dragging = False
            self._drag_start = None
            return True
        
        return False
    
    def _start_selection_rect(self, pos: QPointF) -> None:
        """开始框选"""
        from PyQt6.QtWidgets import QGraphicsScene
        
        scene = self._view.scene()
        if isinstance(scene, QGraphicsScene):
            self._selection_rect_item = QGraphicsRectItem()
            pen = QPen(QColor(0, 120, 215))
            pen.setStyle(Qt.PenStyle.DashLine)
            self._selection_rect_item.setPen(pen)
            self._selection_rect_item.setBrush(Qt.BrushStyle.NoBrush)
            scene.addItem(self._selection_rect_item)
            self._selection_rect_item.setRect(QRectF(pos, pos))
    
    def _clear_selection_rect(self) -> None:
        """清除框选矩形"""
        if self._selection_rect_item:
            from PyQt6.QtWidgets import QGraphicsScene
            scene = self._view.scene()
            if isinstance(scene, QGraphicsScene):
                scene.removeItem(self._selection_rect_item)
            self._selection_rect_item = None
    
    def _handle_transform(self, pos: QPointF) -> None:
        """处理变换操作"""
        # TODO: 实现完整的变换逻辑（缩放、旋转等）
        pass

