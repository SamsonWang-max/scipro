"""分组项"""
from typing import Optional, List
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget, QGraphicsItemGroup
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class GroupItem(BaseItem):
    """分组项"""
    
    def __init__(self, items: Optional[List[BaseItem]] = None, parent: Optional[QGraphicsItem] = None):
        """初始化分组项"""
        super().__init__(parent)
        
        self._items: List[BaseItem] = items or []
        self._group: Optional[QGraphicsItemGroup] = None
        
        # 创建内部组
        self._group = QGraphicsItemGroup()
        for item in self._items:
            if item.parentItem() == self:
                item.setParentItem(None)
            self._group.addToGroup(item)
        
        self._update_bounding_rect()
    
    def add_item(self, item: BaseItem) -> None:
        """添加项到分组"""
        if item not in self._items:
            self._items.append(item)
            if item.parentItem() != self:
                item.setParentItem(self)
            if self._group:
                self._group.addToGroup(item)
            self._update_bounding_rect()
            self.update()
            self.prepareGeometryChange()
    
    def remove_item(self, item: BaseItem) -> None:
        """从分组移除项"""
        if item in self._items:
            self._items.remove(item)
            if self._group:
                self._group.removeFromGroup(item)
            self._update_bounding_rect()
            self.update()
            self.prepareGeometryChange()
    
    def get_items(self) -> List[BaseItem]:
        """获取所有项"""
        return self._items.copy()
    
    def _update_bounding_rect(self) -> None:
        """更新边界矩形"""
        if not self._items:
            self._rect = QRectF()
            return
        
        # 计算所有项的边界
        rect = None
        for item in self._items:
            item_rect = item.boundingRect()
            item_pos = item.pos()
            item_rect.translate(item_pos)
            
            if rect is None:
                rect = item_rect
            else:
                rect = rect.united(item_rect)
        
        self._rect = rect or QRectF()
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        return self._rect
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制分组（子项会自动绘制）"""
        # 分组本身不绘制内容，只绘制选中边框
        pass

