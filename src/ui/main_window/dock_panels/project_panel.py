"""项目面板"""
from typing import Optional, Dict, List
from pathlib import Path
from PyQt6.QtWidgets import (
    QTreeWidget, QTreeWidgetItem, QVBoxLayout,
    QPushButton, QFileDialog, QMenu, QHeaderView
)
from PyQt6.QtCore import Qt, pyqtSignal

from .base_panel import BasePanel

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectPanel(BasePanel):
    """项目面板"""
    
    # 信号
    file_selected = pyqtSignal(str)  # file path
    file_double_clicked = pyqtSignal(str)  # file path
    
    def __init__(self, parent=None):
        """初始化项目面板"""
        super().__init__("项目", parent)
        self._project_path: Optional[Path] = None
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        # 调用基类方法创建布局
        super()._init_ui()
        layout = self.layout()
        
        # 文件树
        self._tree = QTreeWidget(self)
        self._tree.setHeaderLabel("项目文件")
        self._tree.setRootIsDecorated(True)
        self._tree.setItemsExpandable(True)
        self._tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._on_context_menu)
        
        layout.addWidget(self._tree)
        
        # 按钮
        button_layout = QVBoxLayout()
        
        add_btn = QPushButton("添加文件...", self)
        add_btn.clicked.connect(self._on_add_file)
        button_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("刷新", self)
        refresh_btn.clicked.connect(self._refresh)
        button_layout.addWidget(refresh_btn)
        
        layout.addLayout(button_layout)
    
    def set_project_path(self, path: Path) -> None:
        """设置项目路径"""
        self._project_path = path
        self._refresh()
    
    def add_file(self, file_path: str, category: str = "数据") -> None:
        """添加文件"""
        # 查找或创建分类节点
        category_item = None
        for i in range(self._tree.topLevelItemCount()):
            item = self._tree.topLevelItem(i)
            if item.text(0) == category:
                category_item = item
                break
        
        if category_item is None:
            category_item = QTreeWidgetItem(self._tree)
            category_item.setText(0, category)
            category_item.setExpanded(True)
        
        # 添加文件项
        file_item = QTreeWidgetItem(category_item)
        file_item.setText(0, Path(file_path).name)
        file_item.setData(0, Qt.ItemDataRole.UserRole, file_path)
    
    def _refresh(self) -> None:
        """刷新文件树"""
        self._tree.clear()
        
        if self._project_path and self._project_path.exists():
            # 扫描项目目录
            self._scan_directory(self._project_path, self._tree.invisibleRootItem())
    
    def _scan_directory(self, directory: Path, parent_item: QTreeWidgetItem) -> None:
        """扫描目录"""
        try:
            for item_path in sorted(directory.iterdir()):
                if item_path.is_dir():
                    dir_item = QTreeWidgetItem(parent_item)
                    dir_item.setText(0, item_path.name)
                    dir_item.setData(0, Qt.ItemDataRole.UserRole, str(item_path))
                    self._scan_directory(item_path, dir_item)
                else:
                    file_item = QTreeWidgetItem(parent_item)
                    file_item.setText(0, item_path.name)
                    file_item.setData(0, Qt.ItemDataRole.UserRole, str(item_path))
        except PermissionError:
            logger.warning(f"无法访问目录: {directory}")
    
    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """项目双击"""
        file_path = item.data(0, Qt.ItemDataRole.UserRole)
        if file_path:
            self.file_double_clicked.emit(file_path)
    
    def _on_add_file(self) -> None:
        """添加文件"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "添加文件",
            "",
            "所有文件 (*.*)"
        )
        
        for file_path in file_paths:
            self.add_file(file_path)
    
    def _on_context_menu(self, position) -> None:
        """上下文菜单"""
        item = self._tree.itemAt(position)
        if item:
            menu = QMenu(self)
            menu.addAction("打开", lambda: self._open_item(item))
            menu.addAction("删除", lambda: self._remove_item(item))
            menu.exec(self._tree.mapToGlobal(position))
    
    def _open_item(self, item: QTreeWidgetItem) -> None:
        """打开项目"""
        file_path = item.data(0, Qt.ItemDataRole.UserRole)
        if file_path:
            self.file_selected.emit(file_path)
    
    def _remove_item(self, item: QTreeWidgetItem) -> None:
        """删除项目"""
        parent = item.parent()
        if parent:
            parent.removeChild(item)
        else:
            index = self._tree.indexOfTopLevelItem(item)
            self._tree.takeTopLevelItem(index)

