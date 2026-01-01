"""列表编辑器"""
from typing import List, Optional
from PyQt6.QtWidgets import QListWidget, QPushButton, QVBoxLayout, QHBoxLayout, QInputDialog

from .base_editor import BaseEditor


class ListEditor(BaseEditor):
    """列表编辑编辑器"""
    
    def __init__(
        self,
        label: str = "",
        items: Optional[List] = None,
        editable: bool = True,
        parent=None
    ):
        """
        初始化列表编辑器
        
        Args:
            label: 标签
            items: 初始项列表
            editable: 是否可编辑
            parent: 父部件
        """
        self._editable = editable
        super().__init__(label, parent)
        if items:
            self.set_value(items)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 使用垂直布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 列表
        self._list = QListWidget(self)
        main_layout.addWidget(self._list)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 0, 0, 0)
        
        if self._editable:
            self._add_btn = QPushButton("添加", self)
            self._add_btn.clicked.connect(self._on_add)
            btn_layout.addWidget(self._add_btn)
            
            self._remove_btn = QPushButton("删除", self)
            self._remove_btn.clicked.connect(self._on_remove)
            btn_layout.addWidget(self._remove_btn)
        
        main_layout.addLayout(btn_layout)
        
        # 添加到主布局
        widget = QWidget()
        widget.setLayout(main_layout)
        layout.addWidget(widget)
    
    def _on_add(self) -> None:
        """添加项"""
        text, ok = QInputDialog.getText(self, "添加项", "项值:")
        if ok and text:
            self._list.addItem(text)
            self.emit_value_changed()
    
    def _on_remove(self) -> None:
        """删除选中项"""
        current_item = self._list.currentItem()
        if current_item:
            row = self._list.row(current_item)
            self._list.takeItem(row)
            self.emit_value_changed()
    
    def get_value(self) -> List[str]:
        """获取值"""
        items = []
        for i in range(self._list.count()):
            items.append(self._list.item(i).text())
        return items
    
    def set_value(self, value) -> None:
        """设置值"""
        self._list.clear()
        if value:
            for item in value:
                self._list.addItem(str(item))

