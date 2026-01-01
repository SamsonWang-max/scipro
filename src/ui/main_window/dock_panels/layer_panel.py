"""图层面板"""
from typing import Optional, List, Dict
from PyQt6.QtWidgets import (
    QListWidget, QListWidgetItem, QVBoxLayout,
    QPushButton, QMenu, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon

from .base_panel import BasePanel

from src.utils.logger import get_logger

logger = get_logger(__name__)


class LayerPanel(BasePanel):
    """图层面板"""
    
    # 信号
    layer_selected = pyqtSignal(int)  # layer index
    layer_visibility_toggled = pyqtSignal(int, bool)  # layer index, visible
    layer_moved = pyqtSignal(int, int)  # from index, to index
    layer_deleted = pyqtSignal(int)  # layer index
    
    def __init__(self, parent=None):
        """初始化图层面板"""
        super().__init__("图层", parent)
        self._layers: List[Dict] = []
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        # 调用基类方法创建布局
        super()._init_ui()
        layout = self.layout()
        
        # 图层列表
        self._list = QListWidget(self)
        self._list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self._list.itemSelectionChanged.connect(self._on_selection_changed)
        self._list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._list.customContextMenuRequested.connect(self._on_context_menu)
        
        layout.addWidget(self._list)
        
        # 按钮
        add_btn = QPushButton("添加图层", self)
        add_btn.clicked.connect(self._on_add_layer)
        layout.addWidget(add_btn)
        
        delete_btn = QPushButton("删除图层", self)
        delete_btn.clicked.connect(self._on_delete_layer)
        layout.addWidget(delete_btn)
        
        up_btn = QPushButton("上移", self)
        up_btn.clicked.connect(self._on_move_up)
        layout.addWidget(up_btn)
        
        down_btn = QPushButton("下移", self)
        down_btn.clicked.connect(self._on_move_down)
        layout.addWidget(down_btn)
    
    def add_layer(self, name: str, visible: bool = True) -> int:
        """添加图层"""
        layer_info = {"name": name, "visible": visible}
        self._layers.append(layer_info)
        
        item = QListWidgetItem(name, self._list)
        item.setData(Qt.ItemDataRole.UserRole, len(self._layers) - 1)
        item.setCheckState(Qt.CheckState.Checked if visible else Qt.CheckState.Unchecked)
        item.stateChanged.connect(lambda state, idx=len(self._layers)-1: self._on_visibility_changed(idx, state))
        
        return len(self._layers) - 1
    
    def remove_layer(self, index: int) -> None:
        """删除图层"""
        if 0 <= index < len(self._layers):
            self._layers.pop(index)
            item = self._list.takeItem(index)
            if item:
                del item
            
            # 更新索引
            for i in range(self._list.count()):
                item = self._list.item(i)
                if item:
                    old_idx = item.data(Qt.ItemDataRole.UserRole)
                    if old_idx > index:
                        item.setData(Qt.ItemDataRole.UserRole, old_idx - 1)
    
    def get_layer_index(self, name: str) -> Optional[int]:
        """根据名称获取图层索引"""
        for i, layer in enumerate(self._layers):
            if layer["name"] == name:
                return i
        return None
    
    def _refresh_list(self) -> None:
        """刷新列表"""
        self._list.clear()
        for i, layer in enumerate(self._layers):
            item = QListWidgetItem(layer["name"], self._list)
            item.setData(Qt.ItemDataRole.UserRole, i)
            item.setCheckState(Qt.CheckState.Checked if layer["visible"] else Qt.CheckState.Unchecked)
    
    def _on_selection_changed(self) -> None:
        """选择改变"""
        items = self._list.selectedItems()
        if items:
            index = items[0].data(Qt.ItemDataRole.UserRole)
            self.layer_selected.emit(index)
    
    def _on_visibility_changed(self, index: int, state: Qt.CheckState) -> None:
        """可见性改变"""
        visible = state == Qt.CheckState.Checked
        if 0 <= index < len(self._layers):
            self._layers[index]["visible"] = visible
        self.layer_visibility_toggled.emit(index, visible)
    
    def _on_add_layer(self) -> None:
        """添加图层"""
        name, ok = QInputDialog.getText(self, "新图层", "图层名称:")
        if ok and name:
            self.add_layer(name)
    
    def _on_delete_layer(self) -> None:
        """删除图层"""
        items = self._list.selectedItems()
        if items:
            index = items[0].data(Qt.ItemDataRole.UserRole)
            self.remove_layer(index)
            self.layer_deleted.emit(index)
    
    def _on_move_up(self) -> None:
        """上移图层"""
        items = self._list.selectedItems()
        if items:
            current_row = self._list.row(items[0])
            if current_row > 0:
                self._list.insertItem(current_row - 1, self._list.takeItem(current_row))
                self._list.setCurrentRow(current_row - 1)
                
                from_idx = current_row
                to_idx = current_row - 1
                self._layers[from_idx], self._layers[to_idx] = self._layers[to_idx], self._layers[from_idx]
                self.layer_moved.emit(from_idx, to_idx)
    
    def _on_move_down(self) -> None:
        """下移图层"""
        items = self._list.selectedItems()
        if items:
            current_row = self._list.row(items[0])
            if current_row < self._list.count() - 1:
                self._list.insertItem(current_row + 1, self._list.takeItem(current_row))
                self._list.setCurrentRow(current_row + 1)
                
                from_idx = current_row
                to_idx = current_row + 1
                self._layers[from_idx], self._layers[to_idx] = self._layers[to_idx], self._layers[from_idx]
                self.layer_moved.emit(from_idx, to_idx)
    
    def _on_context_menu(self, position) -> None:
        """上下文菜单"""
        item = self._list.itemAt(position)
        if item:
            menu = QMenu(self)
            menu.addAction("重命名", lambda: self._rename_layer(item))
            menu.addAction("删除", lambda: self._on_delete_layer())
            menu.exec(self._list.mapToGlobal(position))
    
    def _rename_layer(self, item: QListWidgetItem) -> None:
        """重命名图层"""
        index = item.data(Qt.ItemDataRole.UserRole)
        old_name = self._layers[index]["name"]
        name, ok = QInputDialog.getText(self, "重命名图层", "图层名称:", text=old_name)
        if ok and name:
            self._layers[index]["name"] = name
            item.setText(name)

