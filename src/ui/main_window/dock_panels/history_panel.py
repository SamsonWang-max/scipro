"""历史面板"""
from typing import List, Dict, Optional
from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QVBoxLayout, QPushButton
from PyQt6.QtCore import pyqtSignal

from .base_panel import BasePanel

from src.utils.logger import get_logger

logger = get_logger(__name__)


class HistoryPanel(BasePanel):
    """历史面板"""
    
    # 信号
    undo_requested = pyqtSignal()
    redo_requested = pyqtSignal()
    history_selected = pyqtSignal(int)  # history index
    
    def __init__(self, parent=None):
        """初始化历史面板"""
        super().__init__("历史", parent)
        self._history: List[Dict] = []
        self._current_index = -1
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        # 调用基类方法创建布局
        super()._init_ui()
        layout = self.layout()
        
        # 历史列表
        self._list = QListWidget(self)
        self._list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self._list)
        
        # 按钮
        button_layout = QVBoxLayout()
        
        undo_btn = QPushButton("撤销", self)
        undo_btn.clicked.connect(self.undo_requested.emit)
        button_layout.addWidget(undo_btn)
        
        redo_btn = QPushButton("重做", self)
        redo_btn.clicked.connect(self.redo_requested.emit)
        button_layout.addWidget(redo_btn)
        
        clear_btn = QPushButton("清空历史", self)
        clear_btn.clicked.connect(self._on_clear)
        button_layout.addWidget(clear_btn)
        
        layout.addLayout(button_layout)
    
    def add_action(self, action_name: str, description: str = "") -> None:
        """添加操作记录"""
        # 移除当前索引之后的历史
        if self._current_index < len(self._history) - 1:
            self._history = self._history[:self._current_index + 1]
        
        # 添加新记录
        history_item = {
            "name": action_name,
            "description": description,
        }
        self._history.append(history_item)
        self._current_index = len(self._history) - 1
        
        # 更新列表
        item = QListWidgetItem(action_name, self._list)
        if description:
            item.setToolTip(description)
        
        # 选中当前项
        self._list.setCurrentRow(self._current_index)
        
        # 限制历史记录数量
        max_history = 100
        if len(self._history) > max_history:
            self._history = self._history[-max_history:]
            self._list.takeItem(0)
    
    def undo(self) -> bool:
        """
        撤销
        
        Returns:
            是否成功撤销
        """
        if self._current_index >= 0:
            self._current_index -= 1
            if self._current_index >= 0:
                self._list.setCurrentRow(self._current_index)
                self.history_selected.emit(self._current_index)
                return True
        return False
    
    def redo(self) -> bool:
        """
        重做
        
        Returns:
            是否成功重做
        """
        if self._current_index < len(self._history) - 1:
            self._current_index += 1
            self._list.setCurrentRow(self._current_index)
            self.history_selected.emit(self._current_index)
            return True
        return False
    
    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        """项目点击"""
        row = self._list.row(item)
        if row != self._current_index:
            self._current_index = row
            self.history_selected.emit(row)
    
    def _on_clear(self) -> None:
        """清空历史"""
        self._history.clear()
        self._list.clear()
        self._current_index = -1

