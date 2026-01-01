"""
属性绑定系统
Property Binding System

实现属性与编辑器的双向绑定
"""

from typing import Any, Optional, Callable, Dict, List
from PyQt6.QtCore import QObject, pyqtSignal
from abc import ABC, abstractmethod

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PropertyBinding(QObject):
    """属性绑定"""
    
    # 信号
    value_changed = pyqtSignal(str, object)  # property_name, new_value
    
    def __init__(self, obj: Any, property_name: str, editor: Any):
        """
        初始化属性绑定
        
        Args:
            obj: 对象
            property_name: 属性名
            editor: 编辑器
        """
        super().__init__()
        self._obj = obj
        self._property_name = property_name
        self._editor = editor
        self._updating = False
        
        # 连接编辑器信号
        self._connect_editor()
        
        # 初始同步
        self.update_from_object()
    
    def _connect_editor(self) -> None:
        """连接编辑器信号"""
        if hasattr(self._editor, 'value_changed'):
            self._editor.value_changed.connect(self._on_editor_changed)
        elif hasattr(self._editor, 'textChanged'):
            self._editor.textChanged.connect(lambda: self._on_editor_changed(self._editor.text()))
        elif hasattr(self._editor, 'valueChanged'):
            self._editor.valueChanged.connect(self._on_editor_changed)
    
    def _on_editor_changed(self, value: Any) -> None:
        """编辑器值改变"""
        if self._updating:
            return
        
        try:
            # 设置对象属性
            setattr(self._obj, self._property_name, value)
            self.value_changed.emit(self._property_name, value)
        except Exception as e:
            logger.error(f"设置属性失败: {self._property_name}, {e}")
    
    def update_from_object(self) -> None:
        """从对象更新编辑器"""
        try:
            value = getattr(self._obj, self._property_name, None)
            self._updating = True
            
            if hasattr(self._editor, 'set_value'):
                self._editor.set_value(value)
            elif hasattr(self._editor, 'setText'):
                self._editor.setText(str(value))
            elif hasattr(self._editor, 'setValue'):
                self._editor.setValue(value)
            
            self._updating = False
        except Exception as e:
            logger.error(f"更新编辑器失败: {self._property_name}, {e}")
            self._updating = False
    
    @property
    def property_name(self) -> str:
        """属性名"""
        return self._property_name
    
    @property
    def editor(self) -> Any:
        """编辑器"""
        return self._editor


class PropertyGroup(QObject):
    """属性组"""
    
    # 信号
    property_changed = pyqtSignal(str, object)  # property_name, value
    
    def __init__(self, name: str, obj: Optional[Any] = None):
        """
        初始化属性组
        
        Args:
            name: 组名
            obj: 对象
        """
        super().__init__()
        self._name = name
        self._obj = obj
        self._bindings: Dict[str, PropertyBinding] = {}
        self._properties: Dict[str, Any] = {}
    
    def add_binding(self, property_name: str, editor: Any) -> PropertyBinding:
        """
        添加属性绑定
        
        Args:
            property_name: 属性名
            editor: 编辑器
            
        Returns:
            属性绑定
        """
        if self._obj:
            binding = PropertyBinding(self._obj, property_name, editor)
            binding.value_changed.connect(self.property_changed.emit)
            self._bindings[property_name] = binding
            return binding
        return None
    
    def update_all(self) -> None:
        """更新所有绑定"""
        for binding in self._bindings.values():
            binding.update_from_object()
    
    def set_object(self, obj: Any) -> None:
        """设置对象"""
        self._obj = obj
        # 重新创建绑定
        for property_name, editor in [(name, b.editor) for name, b in self._bindings.items()]:
            if self._obj:
                binding = PropertyBinding(self._obj, property_name, editor)
                binding.value_changed.connect(self.property_changed.emit)
                self._bindings[property_name] = binding
    
    @property
    def name(self) -> str:
        """组名"""
        return self._name
    
    @property
    def bindings(self) -> Dict[str, PropertyBinding]:
        """所有绑定"""
        return self._bindings.copy()

