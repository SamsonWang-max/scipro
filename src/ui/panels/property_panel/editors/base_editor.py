"""属性编辑器基类"""
from typing import Optional, Any
from abc import ABC, abstractmethod
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PyQt6.QtCore import pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BaseEditor(QWidget):
    """属性编辑器基类"""
    
    # 信号
    value_changed = pyqtSignal(object)  # new value
    
    def __init__(self, label: str = "", parent=None):
        """
        初始化编辑器
        
        Args:
            label: 标签文本
            parent: 父部件
        """
        super().__init__(parent)
        self._label = label
        self._value = None
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if self._label:
            label_widget = QLabel(self._label, self)
            layout.addWidget(label_widget)
        
        self._create_widgets(layout)
    
    @abstractmethod
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建编辑器控件（子类实现）"""
        pass
    
    @abstractmethod
    def get_value(self) -> Any:
        """获取值"""
        pass
    
    @abstractmethod
    def set_value(self, value: Any) -> None:
        """设置值"""
        pass
    
    def emit_value_changed(self) -> None:
        """发射值改变信号"""
        self.value_changed.emit(self.get_value())

