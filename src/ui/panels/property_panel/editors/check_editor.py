"""复选框编辑器"""
from PyQt6.QtWidgets import QCheckBox, QHBoxLayout

from .base_editor import BaseEditor


class CheckEditor(BaseEditor):
    """复选框编辑器"""
    
    def __init__(self, label: str = "", text: str = "", parent=None):
        """
        初始化复选框编辑器
        
        Args:
            label: 标签（左侧）
            text: 复选框文本
            parent: 父部件
        """
        self._check_text = text
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        self._checkbox = QCheckBox(self._check_text, self)
        self._checkbox.stateChanged.connect(self.emit_value_changed)
        layout.addWidget(self._checkbox)
        layout.addStretch()
    
    def get_value(self) -> bool:
        """获取值"""
        return self._checkbox.isChecked()
    
    def set_value(self, value) -> None:
        """设置值"""
        if value is None:
            value = False
        self._checkbox.setChecked(bool(value))

