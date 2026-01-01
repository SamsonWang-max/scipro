"""文本编辑器"""
from typing import Optional
from PyQt6.QtWidgets import QLineEdit, QTextEdit, QHBoxLayout

from .base_editor import BaseEditor


class TextEditor(BaseEditor):
    """文本输入编辑器（单行、多行）"""
    
    def __init__(
        self,
        label: str = "",
        multiline: bool = False,
        placeholder: str = "",
        parent=None
    ):
        """
        初始化文本编辑器
        
        Args:
            label: 标签
            multiline: 是否多行
            placeholder: 占位符
            parent: 父部件
        """
        self._multiline = multiline
        self._placeholder = placeholder
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        if self._multiline:
            self._editor = QTextEdit(self)
            self._editor.setPlaceholderText(self._placeholder)
            self._editor.setMaximumHeight(100)
            self._editor.textChanged.connect(self.emit_value_changed)
        else:
            self._editor = QLineEdit(self)
            self._editor.setPlaceholderText(self._placeholder)
            self._editor.textChanged.connect(self.emit_value_changed)
            self._editor.editingFinished.connect(self.emit_value_changed)
        
        layout.addWidget(self._editor)
    
    def get_value(self) -> str:
        """获取值"""
        if self._multiline:
            return self._editor.toPlainText()
        else:
            return self._editor.text()
    
    def set_value(self, value) -> None:
        """设置值"""
        if value is None:
            value = ""
        
        text = str(value)
        if self._multiline:
            self._editor.setPlainText(text)
        else:
            self._editor.setText(text)

