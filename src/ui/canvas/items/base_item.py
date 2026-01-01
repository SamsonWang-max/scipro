"""
图形项基类
Base Item

所有图形项的基类
"""

from typing import Optional, Dict, Any, List
from PyQt6.QtWidgets import (
    QGraphicsItem, QGraphicsObject, QMenu, QGraphicsSceneContextMenuEvent,
    QStyleOptionGraphicsItem, QWidget
)
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QPainterPath

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BaseItem(QGraphicsObject):
    """图形项基类"""
    
    # 信号
    selection_changed = pyqtSignal(bool)  # is_selected
    property_changed = pyqtSignal(str, object)  # property_name, value
    double_clicked = pyqtSignal()
    
    def __init__(self, parent: Optional[QGraphicsItem] = None):
        """初始化图形项"""
        super().__init__(parent)
        
        # 选择状态
        self._selected = False
        self._selectable = True
        
        # 变换控制点
        self._show_handles = False
        self._handle_size = 8.0
        
        # 属性绑定
        self._properties: Dict[str, Any] = {}
        
        # 设置标志
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsScenePositionChanges, True)
        
        # 启用缓存以提高性能
        self.setCacheMode(QGraphicsItem.CacheModeFlag.DeviceCoordinateCache)
    
    # ==================== 选择状态 ====================
    
    def set_selected(self, selected: bool) -> None:
        """设置选择状态"""
        if self._selected != selected:
            self._selected = selected
            self._show_handles = selected
            self.update()
            self.selection_changed.emit(selected)
    
    def is_selected(self) -> bool:
        """是否被选中"""
        return self._selected
    
    def set_selectable(self, selectable: bool) -> None:
        """设置是否可选"""
        self._selectable = selectable
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, selectable)
    
    def is_selectable(self) -> bool:
        """是否可选"""
        return self._selectable
    
    # ==================== 变换控制点 ====================
    
    def show_handles(self, show: bool) -> None:
        """显示/隐藏控制点"""
        self._show_handles = show
        self.update()
    
    def get_handle_rect(self, handle_index: int) -> QRectF:
        """
        获取控制点矩形
        
        Args:
            handle_index: 控制点索引（0-7：四个角 + 四个边）
            
        Returns:
            控制点矩形
        """
        rect = self.boundingRect()
        handle_size = self._handle_size
        
        handles = [
            # 四个角
            QRectF(rect.left(), rect.top(), handle_size, handle_size),  # 0: 左上
            QRectF(rect.right() - handle_size, rect.top(), handle_size, handle_size),  # 1: 右上
            QRectF(rect.right() - handle_size, rect.bottom() - handle_size, handle_size, handle_size),  # 2: 右下
            QRectF(rect.left(), rect.bottom() - handle_size, handle_size, handle_size),  # 3: 左下
            # 四个边
            QRectF(rect.center().x() - handle_size / 2, rect.top(), handle_size, handle_size),  # 4: 上
            QRectF(rect.right() - handle_size, rect.center().y() - handle_size / 2, handle_size, handle_size),  # 5: 右
            QRectF(rect.center().x() - handle_size / 2, rect.bottom() - handle_size, handle_size, handle_size),  # 6: 下
            QRectF(rect.left(), rect.center().y() - handle_size / 2, handle_size, handle_size),  # 7: 左
        ]
        
        if 0 <= handle_index < len(handles):
            return handles[handle_index]
        return QRectF()
    
    def get_handle_at(self, pos: QPointF) -> Optional[int]:
        """获取位置处的控制点索引"""
        for i in range(8):
            if self.get_handle_rect(i).contains(pos):
                return i
        return None
    
    # ==================== 属性系统 ====================
    
    def set_property(self, name: str, value: Any) -> None:
        """设置属性"""
        old_value = self._properties.get(name)
        if old_value != value:
            self._properties[name] = value
            self.property_changed.emit(name, value)
            self.update()
    
    def get_property(self, name: str, default: Any = None) -> Any:
        """获取属性"""
        return self._properties.get(name, default)
    
    def get_properties(self) -> Dict[str, Any]:
        """获取所有属性"""
        return self._properties.copy()
    
    # ==================== 绘图 ====================
    
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制项"""
        # 绘制项内容（子类实现）
        self.draw_item(painter, option, widget)
        
        # 绘制选中边框和控制点
        if self._show_handles:
            self._draw_selection_handles(painter)
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """
        绘制项内容（子类重写）
        
        Args:
            painter: 绘制器
            option: 样式选项
            widget: 部件
        """
        pass
    
    def _draw_selection_handles(self, painter: QPainter) -> None:
        """绘制选中状态的控制点和边框"""
        rect = self.boundingRect()
        
        # 绘制边框
        pen = QPen(QColor(0, 120, 215))
        pen.setWidth(2)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)
        
        # 绘制控制点
        handle_color = QColor(255, 255, 255)
        handle_border = QColor(0, 120, 215)
        
        for i in range(8):
            handle_rect = self.get_handle_rect(i)
            
            # 填充
            painter.setBrush(QBrush(handle_color))
            painter.setPen(QPen(handle_border, 2))
            painter.drawRect(handle_rect)
    
    # ==================== 边界矩形 ====================
    
    def boundingRect(self) -> QRectF:
        """边界矩形（子类必须重写）"""
        return QRectF()
    
    def shape(self) -> QPainterPath:
        """形状（默认使用边界矩形）"""
        path = QPainterPath()
        path.addRect(self.boundingRect())
        return path
    
    # ==================== 事件处理 ====================
    
    def mousePressEvent(self, event) -> None:
        """鼠标按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            # 检查是否点击了控制点
            handle = self.get_handle_at(event.pos())
            if handle is not None:
                # 开始变换
                self._transform_handle = handle
                self._transform_start_pos = event.pos()
                self._transform_start_transform = self.transform()
                event.accept()
                return
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event) -> None:
        """鼠标移动事件"""
        if hasattr(self, '_transform_handle'):
            # 变换操作
            self._handle_transform(event.pos())
            event.accept()
            return
        
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event) -> None:
        """鼠标释放事件"""
        if hasattr(self, '_transform_handle'):
            delattr(self, '_transform_handle')
            event.accept()
            return
        
        super().mouseReleaseEvent(event)
    
    def mouseDoubleClickEvent(self, event) -> None:
        """双击事件"""
        self.double_clicked.emit()
        super().mouseDoubleClickEvent(event)
    
    def contextMenuEvent(self, event: QGraphicsSceneContextMenuEvent) -> None:
        """上下文菜单事件"""
        menu = self.create_context_menu()
        if menu:
            menu.exec(event.screenPos())
        event.accept()
    
    def create_context_menu(self) -> Optional[QMenu]:
        """创建上下文菜单（子类可重写）"""
        menu = QMenu()
        # 子类可以添加自定义菜单项
        return menu
    
    def _handle_transform(self, pos: QPointF) -> None:
        """处理变换操作（简化版，子类可重写）"""
        # TODO: 实现完整的变换逻辑（缩放、旋转等）
        pass
    
    # ==================== 几何变化 ====================
    
    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:
        """项变化通知"""
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedHasChanged:
            self.set_selected(bool(value))
        
        return super().itemChange(change, value)

