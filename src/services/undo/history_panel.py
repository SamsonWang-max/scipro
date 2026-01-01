"""
历史面板
History Panel

操作历史列表 UI
"""

from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QPushButton, QHBoxLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor

from .undo_manager import UndoManager

from src.utils.logger import get_logger

logger = get_logger(__name__)


class HistoryPanel(QWidget):
    """历史面板"""
    
    # 信号
    history_item_selected = pyqtSignal(int)  # 历史索引
    
    def __init__(self, undo_manager: Optional[UndoManager] = None, parent=None):
        """
        初始化历史面板
        
        Args:
            undo_manager: 撤销管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._undo_manager = undo_manager
        self._current_index = -1  # 当前位置
        
        self._init_ui()
        
        # 连接信号
        if self._undo_manager:
            self._undo_manager.history_changed.connect(self._refresh)
            self._undo_manager.save_point_changed.connect(self._refresh)
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题
        title_label = QLabel("操作历史", self)
        title_label.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(title_label)
        
        # 历史列表
        self._history_list = QListWidget(self)
        self._history_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self._history_list)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self._undo_btn = QPushButton("撤销", self)
        self._undo_btn.clicked.connect(self._on_undo)
        button_layout.addWidget(self._undo_btn)
        
        self._redo_btn = QPushButton("重做", self)
        self._redo_btn.clicked.connect(self._on_redo)
        button_layout.addWidget(self._redo_btn)
        
        button_layout.addStretch()
        
        clear_btn = QPushButton("清空", self)
        clear_btn.clicked.connect(self._on_clear)
        button_layout.addWidget(clear_btn)
        
        layout.addLayout(button_layout)
        
        # 刷新显示
        self._refresh()
    
    def _refresh(self) -> None:
        """刷新显示"""
        self._history_list.clear()
        
        if not self._undo_manager:
            return
        
        history = self._undo_manager.get_history()
        undo_stack = self._undo_manager._history.get_undo_stack()
        redo_stack = self._undo_manager._history.get_redo_stack()
        
        # 显示撤销栈（从新到旧）
        for i, command in enumerate(reversed(undo_stack)):
            item = QListWidgetItem(f"撤销: {command.get_description()}")
            item.setData(Qt.ItemDataRole.UserRole, len(undo_stack) - 1 - i)
            
            # 标记保存点
            if history["save_point_index"] == len(undo_stack) - 1 - i:
                item.setBackground(QColor(200, 255, 200))
                item.setText(f"● {item.text()}")
            
            self._history_list.addItem(item)
        
        # 当前位置指示
        if undo_stack:
            current_item = QListWidgetItem("━━━ 当前位置 ━━━")
            current_item.setFlags(Qt.ItemFlag.NoItemFlags)  # 不可选择
            current_item.setForeground(QColor(100, 100, 100))
            self._history_list.addItem(current_item)
        
        # 显示重做栈（从旧到新）
        for i, command in enumerate(redo_stack):
            item = QListWidgetItem(f"重做: {command.get_description()}")
            item.setData(Qt.ItemDataRole.UserRole, len(undo_stack) + i)
            item.setForeground(QColor(150, 150, 150))  # 灰色显示
            self._history_list.addItem(item)
        
        # 更新按钮状态
        self._undo_btn.setEnabled(self._undo_manager.can_undo())
        self._redo_btn.setEnabled(self._undo_manager.can_redo())
        
        # 更新当前位置
        self._current_index = len(undo_stack) - 1
    
    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        """项目点击"""
        index = item.data(Qt.ItemDataRole.UserRole)
        if index is not None:
            self._jump_to_index(index)
    
    def _jump_to_index(self, target_index: int) -> None:
        """
        跳转到指定历史点
        
        Args:
            target_index: 目标索引
        """
        if not self._undo_manager:
            return
        
        history = self._undo_manager.get_history()
        current_index = history["undo_count"] - 1
        
        if target_index < current_index:
            # 需要撤销
            steps = current_index - target_index
            for _ in range(steps):
                self._undo_manager.undo()
        elif target_index > current_index:
            # 需要重做
            steps = target_index - current_index
            for _ in range(steps):
                self._undo_manager.redo()
    
    def _on_undo(self) -> None:
        """撤销"""
        if self._undo_manager:
            self._undo_manager.undo()
    
    def _on_redo(self) -> None:
        """重做"""
        if self._undo_manager:
            self._undo_manager.redo()
    
    def _on_clear(self) -> None:
        """清空历史"""
        if self._undo_manager:
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self, "确认", "确定要清空操作历史吗？"
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._undo_manager.clear_history()
    
    def set_undo_manager(self, undo_manager: UndoManager) -> None:
        """设置撤销管理器"""
        # 断开旧连接
        if self._undo_manager:
            self._undo_manager.history_changed.disconnect(self._refresh)
            self._undo_manager.save_point_changed.disconnect(self._refresh)
        
        self._undo_manager = undo_manager
        
        # 连接新信号
        if self._undo_manager:
            self._undo_manager.history_changed.connect(self._refresh)
            self._undo_manager.save_point_changed.connect(self._refresh)
        
        self._refresh()

