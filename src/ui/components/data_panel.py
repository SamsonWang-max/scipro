"""
数据面板
Data Panel

显示和管理已加载的数据集
"""

from typing import Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QTreeWidget, QTreeWidgetItem, QPushButton,
    QMenu, QLabel, QHeaderView,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction

from src.core.data_engine import DataEngine


class DataPanel(QWidget):
    """
    数据面板
    
    显示已加载的数据集列表，支持选择、删除等操作
    """
    
    # 信号
    dataset_selected = pyqtSignal(str)  # 数据集被选中
    dataset_removed = pyqtSignal(str)   # 数据集被删除
    
    def __init__(
        self,
        data_engine: DataEngine,
        parent: Optional[QWidget] = None
    ):
        """
        初始化数据面板
        
        Args:
            data_engine: 数据引擎
            parent: 父组件
        """
        super().__init__(parent)
        
        self._data_engine = data_engine
        
        self._init_ui()
        self._init_connections()
        
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)
        
        # 标题栏
        title_layout = QHBoxLayout()
        title_label = QLabel("数据集")
        title_label.setStyleSheet("font-weight: bold;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(60)
        refresh_btn.clicked.connect(self.refresh)
        title_layout.addWidget(refresh_btn)
        
        layout.addLayout(title_layout)
        
        # 数据集树
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["名称", "类型", "大小"])
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._show_context_menu)
        self._tree.itemSelectionChanged.connect(self._on_selection_changed)
        self._tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        
        # 设置列宽
        header = self._tree.header()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self._tree)
        
        # 底部按钮
        button_layout = QHBoxLayout()
        
        import_btn = QPushButton("导入")
        import_btn.clicked.connect(self._on_import)
        button_layout.addWidget(import_btn)
        
        remove_btn = QPushButton("删除")
        remove_btn.clicked.connect(self._on_remove)
        button_layout.addWidget(remove_btn)
        
        layout.addLayout(button_layout)
        
    def _init_connections(self) -> None:
        """初始化信号连接"""
        pass
        
    def refresh(self) -> None:
        """刷新数据集列表"""
        self._tree.clear()
        
        for name in self._data_engine.dataset_names:
            info = self._data_engine.get_info(name)
            
            item = QTreeWidgetItem()
            item.setText(0, name)
            item.setText(1, info.dtype)
            item.setText(2, self._format_size(info.size_bytes))
            item.setData(0, Qt.ItemDataRole.UserRole, name)
            
            # 如果有列信息，添加子项
            if info.columns:
                for col in info.columns:
                    child = QTreeWidgetItem()
                    child.setText(0, col)
                    item.addChild(child)
                    
            self._tree.addTopLevelItem(item)
            
    def _format_size(self, size_bytes: int) -> str:
        """格式化大小显示"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 ** 2:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / 1024 ** 2:.1f} MB"
            
    def _show_context_menu(self, pos) -> None:
        """显示右键菜单"""
        item = self._tree.itemAt(pos)
        if not item:
            return
            
        menu = QMenu(self)
        
        view_action = QAction("查看", self)
        view_action.triggered.connect(lambda: self._on_view(item))
        menu.addAction(view_action)
        
        menu.addSeparator()
        
        remove_action = QAction("删除", self)
        remove_action.triggered.connect(lambda: self._on_remove_item(item))
        menu.addAction(remove_action)
        
        menu.exec(self._tree.mapToGlobal(pos))
        
    def _on_selection_changed(self) -> None:
        """选择变化"""
        items = self._tree.selectedItems()
        if items:
            name = items[0].data(0, Qt.ItemDataRole.UserRole)
            if name:
                self.dataset_selected.emit(name)
                
    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """双击项目"""
        name = item.data(0, Qt.ItemDataRole.UserRole)
        if name:
            self._on_view(item)
            
    def _on_view(self, item: QTreeWidgetItem) -> None:
        """查看数据集"""
        name = item.data(0, Qt.ItemDataRole.UserRole)
        if name:
            # TODO: 打开数据查看器
            pass
            
    def _on_import(self) -> None:
        """导入数据"""
        # 通过主窗口触发导入
        pass
        
    def _on_remove(self) -> None:
        """删除选中的数据集"""
        items = self._tree.selectedItems()
        for item in items:
            self._on_remove_item(item)
            
    def _on_remove_item(self, item: QTreeWidgetItem) -> None:
        """删除指定数据集"""
        name = item.data(0, Qt.ItemDataRole.UserRole)
        if name:
            try:
                self._data_engine.remove_dataset(name)
                self.dataset_removed.emit(name)
                self.refresh()
            except KeyError:
                pass

