"""
项目浏览器
Project Browser

项目文件树和资源管理
"""

from typing import Optional, List, Dict, Any
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTreeWidget,
    QTreeWidgetItem, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QSplitter, QGroupBox, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QIcon

from .project_model import Project, Page, DataReference
from .project_manager import ProjectManager

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectBrowser(QWidget):
    """项目浏览器"""
    
    # 信号
    page_selected = pyqtSignal(str)  # page_id
    element_selected = pyqtSignal(str)  # element_id
    data_reference_selected = pyqtSignal(str)  # data_id
    
    def __init__(self, project_manager: Optional[ProjectManager] = None, parent=None):
        """
        初始化项目浏览器
        
        Args:
            project_manager: 项目管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._project_manager = project_manager
        self._project: Optional[Project] = None
        
        self._init_ui()
        
        # 连接项目管理器信号
        if self._project_manager:
            self._project_manager.project_opened.connect(self._on_project_opened)
            self._project_manager.project_closed.connect(self._on_project_closed)
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题
        title_label = QLabel("项目浏览器", self)
        title_label.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(title_label)
        
        # 分割器
        splitter = QSplitter(Qt.Orientation.Vertical, self)
        
        # 页面树
        pages_group = QGroupBox("页面", self)
        pages_layout = QVBoxLayout()
        
        self._pages_tree = QTreeWidget(self)
        self._pages_tree.setHeaderLabel("页面")
        self._pages_tree.itemDoubleClicked.connect(self._on_page_double_clicked)
        pages_layout.addWidget(self._pages_tree)
        
        pages_group.setLayout(pages_layout)
        splitter.addWidget(pages_group)
        
        # 数据资源
        data_group = QGroupBox("数据资源", self)
        data_layout = QVBoxLayout()
        
        # 搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("搜索:", self)
        search_layout.addWidget(search_label)
        
        self._data_search = QLineEdit(self)
        self._data_search.setPlaceholderText("搜索资源...")
        self._data_search.textChanged.connect(self._on_data_search)
        search_layout.addWidget(self._data_search)
        data_layout.addLayout(search_layout)
        
        self._data_list = QListWidget(self)
        self._data_list.itemDoubleClicked.connect(self._on_data_double_clicked)
        data_layout.addWidget(self._data_list)
        
        data_group.setLayout(data_layout)
        splitter.addWidget(data_group)
        
        splitter.setSizes([200, 200])
        layout.addWidget(splitter)
    
    def _on_project_opened(self, project: Project) -> None:
        """项目打开"""
        self._project = project
        self._refresh()
    
    def _on_project_closed(self) -> None:
        """项目关闭"""
        self._project = None
        self._refresh()
    
    def _refresh(self) -> None:
        """刷新显示"""
        self._refresh_pages()
        self._refresh_data_resources()
    
    def _refresh_pages(self) -> None:
        """刷新页面树"""
        self._pages_tree.clear()
        
        if not self._project:
            return
        
        # 添加页面
        for page in self._project.pages:
            page_item = QTreeWidgetItem(self._pages_tree)
            page_item.setText(0, page.name)
            page_item.setData(0, Qt.ItemDataRole.UserRole, page.page_id)
            
            # 标记当前页面
            if page.page_id == self._project.current_page_id:
                page_item.setForeground(0, Qt.GlobalColor.blue)
            
            # 添加元素
            for element in page.elements:
                element_item = QTreeWidgetItem(page_item)
                element_item.setText(0, f"{element.element_type}: {element.element_id[:8]}")
                element_item.setData(0, Qt.ItemDataRole.UserRole, element.element_id)
        
        # 展开所有
        self._pages_tree.expandAll()
    
    def _refresh_data_resources(self) -> None:
        """刷新数据资源列表"""
        self._data_list.clear()
        
        if not self._project:
            return
        
        # 添加数据引用
        for ref in self._project.data_references:
            item = QListWidgetItem(self._data_list)
            item.setText(f"{ref.name} ({ref.data_type})")
            item.setData(Qt.ItemDataRole.UserRole, ref.data_id)
            
            # 显示路径
            if ref.file_path:
                item.setToolTip(ref.file_path)
            
            # 标记嵌入的资源
            if ref.embedded:
                item.setForeground(Qt.GlobalColor.green)
    
    def _on_page_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """页面双击"""
        page_id = item.data(0, Qt.ItemDataRole.UserRole)
        if page_id:
            self.page_selected.emit(page_id)
            if self._project_manager:
                self._project_manager.set_current_page(page_id)
                self._refresh_pages()
    
    def _on_data_double_clicked(self, item: QListWidgetItem) -> None:
        """数据资源双击"""
        data_id = item.data(Qt.ItemDataRole.UserRole)
        if data_id:
            self.data_reference_selected.emit(data_id)
    
    def _on_data_search(self, text: str) -> None:
        """数据搜索"""
        # TODO: 实现搜索过滤
        pass
    
    def set_project_manager(self, project_manager: ProjectManager) -> None:
        """设置项目管理器"""
        self._project_manager = project_manager
        if project_manager:
            self._project_manager.project_opened.connect(self._on_project_opened)
            self._project_manager.project_closed.connect(self._on_project_closed)
        
        # 加载当前项目
        if project_manager:
            current_project = project_manager.get_current_project()
            if current_project:
                self._on_project_opened(current_project)

