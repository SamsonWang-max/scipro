"""下拉选择编辑器"""
from typing import List, Optional
from PyQt6.QtWidgets import QComboBox, QHBoxLayout

from .base_editor import BaseEditor


class ComboEditor(BaseEditor):
    """下拉选择编辑器"""
    
    def __init__(
        self,
        label: str = "",
        items: Optional[List] = None,
        editable: bool = False,
        parent=None
    ):
        """
        初始化下拉选择编辑器
        
        Args:
            label: 标签
            items: 选项列表
            editable: 是否可编辑
            parent: 父部件
        """
        self._items = items or []
        self._editable = editable
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        self._combo = QComboBox(self)
        self._combo.setEditable(self._editable)
        self._combo.addItems([str(item) for item in self._items])
        self._combo.currentTextChanged.connect(self.emit_value_changed)
        layout.addWidget(self._combo)
    
    def set_items(self, items: List) -> None:
        """设置选项"""
        self._items = items
        self._combo.clear()
        self._combo.addItems([str(item) for item in items])
    
    def get_value(self):
        """获取值"""
        if self._editable:
            return self._combo.currentText()
        else:
            index = self._combo.currentIndex()
            if 0 <= index < len(self._items):
                return self._items[index]
            return None
    
    def set_value(self, value) -> None:
        """设置值"""
        if value is None:
            return
        
        # 尝试通过值匹配
        try:
            index = self._items.index(value)
            self._combo.setCurrentIndex(index)
        except (ValueError, AttributeError):
            # 尝试通过文本匹配
            text = str(value)
            index = self._combo.findText(text)
            if index >= 0:
                self._combo.setCurrentIndex(index)
            elif self._editable:
                self._combo.setEditText(text)

