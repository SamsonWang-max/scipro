"""
选择管理器
Selection Manager

管理画布中的选择状态
"""

from typing import List, Set, Optional, Callable, Type
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, pyqtSignal

from .items.base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class SelectionManager:
    """选择管理器"""
    
    # 信号
    selection_changed = pyqtSignal(list)  # selected items
    item_selected = pyqtSignal(BaseItem)
    item_deselected = pyqtSignal(BaseItem)
    
    def __init__(self, scene: QGraphicsScene):
        """
        初始化选择管理器
        
        Args:
            scene: 图形场景
        """
        self._scene = scene
        self._selected_items: Set[BaseItem] = set()
        self._selection_rect: Optional[QRectF] = None
    
    # ==================== 单选 ====================
    
    def select_item(self, item: BaseItem, add: bool = False) -> None:
        """
        选择项
        
        Args:
            item: 要选择的项
            add: 是否添加到选择（多选模式）
        """
        if not add:
            self.clear_selection()
        
        if item not in self._selected_items:
            self._selected_items.add(item)
            item.set_selected(True)
            self.item_selected.emit(item)
            self.selection_changed.emit(self.get_selected_items())
    
    def deselect_item(self, item: BaseItem) -> None:
        """取消选择项"""
        if item in self._selected_items:
            self._selected_items.remove(item)
            item.set_selected(False)
            self.item_deselected.emit(item)
            self.selection_changed.emit(self.get_selected_items())
    
    def toggle_selection(self, item: BaseItem) -> None:
        """切换选择状态"""
        if item in self._selected_items:
            self.deselect_item(item)
        else:
            self.select_item(item, add=True)
    
    # ==================== 多选 ====================
    
    def select_items(self, items: List[BaseItem], add: bool = False) -> None:
        """
        选择多个项
        
        Args:
            items: 要选择的项列表
            add: 是否添加到选择
        """
        if not add:
            self.clear_selection()
        
        for item in items:
            if item not in self._selected_items:
                self._selected_items.add(item)
                item.set_selected(True)
                self.item_selected.emit(item)
        
        self.selection_changed.emit(self.get_selected_items())
    
    def select_rect(self, rect: QRectF, add: bool = False) -> List[BaseItem]:
        """
        框选
        
        Args:
            rect: 选择矩形
            add: 是否添加到选择
            
        Returns:
            选中的项列表
        """
        if not add:
            self.clear_selection()
        
        # 查找矩形内的项
        items_in_rect = []
        for item in self._scene.items(rect, Qt.ItemSelectionMode.IntersectsItemBoundingRect):
            if isinstance(item, BaseItem) and item.is_selectable():
                items_in_rect.append(item)
                if item not in self._selected_items:
                    self._selected_items.add(item)
                    item.set_selected(True)
                    self.item_selected.emit(item)
        
        self.selection_changed.emit(self.get_selected_items())
        return items_in_rect
    
    # ==================== 全选/反选 ====================
    
    def select_all(self) -> None:
        """全选"""
        all_items = []
        for item in self._scene.items():
            if isinstance(item, BaseItem) and item.is_selectable():
                all_items.append(item)
        
        self.select_items(all_items)
    
    def invert_selection(self) -> None:
        """反选"""
        all_items = []
        for item in self._scene.items():
            if isinstance(item, BaseItem) and item.is_selectable():
                all_items.append(item)
        
        for item in all_items:
            self.toggle_selection(item)
    
    def clear_selection(self) -> None:
        """清除选择"""
        for item in list(self._selected_items):
            item.set_selected(False)
            self.item_deselected.emit(item)
        
        self._selected_items.clear()
        self.selection_changed.emit([])
    
    # ==================== 按类型选择 ====================
    
    def select_by_type(self, item_type: Type[BaseItem], add: bool = False) -> List[BaseItem]:
        """
        按类型选择
        
        Args:
            item_type: 项类型
            add: 是否添加到选择
            
        Returns:
            选中的项列表
        """
        if not add:
            self.clear_selection()
        
        selected = []
        for item in self._scene.items():
            if isinstance(item, item_type) and item.is_selectable():
                if item not in self._selected_items:
                    self._selected_items.add(item)
                    item.set_selected(True)
                    self.item_selected.emit(item)
                selected.append(item)
        
        self.selection_changed.emit(self.get_selected_items())
        return selected
    
    # ==================== 查询 ====================
    
    def get_selected_items(self) -> List[BaseItem]:
        """获取选中的项列表"""
        return list(self._selected_items)
    
    def get_first_selected(self) -> Optional[BaseItem]:
        """获取第一个选中的项"""
        if self._selected_items:
            return next(iter(self._selected_items))
        return None
    
    def is_selected(self, item: BaseItem) -> bool:
        """项是否被选中"""
        return item in self._selected_items
    
    def count(self) -> int:
        """选中项数量"""
        return len(self._selected_items)
    
    def has_selection(self) -> bool:
        """是否有选中项"""
        return len(self._selected_items) > 0

