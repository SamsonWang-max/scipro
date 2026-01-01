"""文件路径编辑器"""
from pathlib import Path
from PyQt6.QtWidgets import QLineEdit, QPushButton, QFileDialog, QHBoxLayout

from .base_editor import BaseEditor


class FileEditor(BaseEditor):
    """文件路径选择编辑器"""
    
    def __init__(
        self,
        label: str = "",
        filter: str = "所有文件 (*.*)",
        parent=None
    ):
        """
        初始化文件编辑器
        
        Args:
            label: 标签
            filter: 文件过滤器
            parent: 父部件
        """
        self._filter = filter
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 路径输入
        self._path_edit = QLineEdit(self)
        self._path_edit.textChanged.connect(self.emit_value_changed)
        layout.addWidget(self._path_edit)
        
        # 浏览按钮
        self._browse_btn = QPushButton("浏览...", self)
        self._browse_btn.clicked.connect(self._on_browse_clicked)
        layout.addWidget(self._browse_btn)
    
    def _on_browse_clicked(self) -> None:
        """浏览按钮点击"""
        current_path = self._path_edit.text()
        file_path, _ = QFileDialog.getOpenFileName(self, "选择文件", current_path, self._filter)
        if file_path:
            self.set_value(file_path)
            self.emit_value_changed()
    
    def get_value(self) -> str:
        """获取值"""
        return self._path_edit.text()
    
    def set_value(self, value) -> None:
        """设置值"""
        if value is None:
            value = ""
        self._path_edit.setText(str(value))

