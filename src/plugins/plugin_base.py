"""
插件基类
Plugin Base

定义插件的基础接口和元数据
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget, QMenu


class PluginCategory(Enum):
    """插件分类"""
    VISUALIZATION = auto()  # 可视化
    ANALYSIS = auto()       # 分析
    IO = auto()             # 输入输出
    TOOLS = auto()          # 工具
    THEME = auto()          # 主题
    OTHER = auto()          # 其他


class PluginState(Enum):
    """插件状态"""
    UNLOADED = auto()    # 未加载
    LOADED = auto()      # 已加载
    ACTIVATED = auto()   # 已激活
    DEACTIVATED = auto() # 已停用
    ERROR = auto()       # 错误


@dataclass
class PluginMetadata:
    """
    插件元数据
    
    描述插件的基本信息
    """
    name: str
    version: str
    author: str
    description: str = ""
    email: str = ""
    website: str = ""
    category: PluginCategory = PluginCategory.OTHER
    dependencies: List[str] = field(default_factory=list)
    min_app_version: str = "1.0.0"
    license: str = "MIT"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "description": self.description,
            "email": self.email,
            "website": self.website,
            "category": self.category.name,
            "dependencies": self.dependencies,
            "min_app_version": self.min_app_version,
            "license": self.license,
        }


class PluginContext:
    """
    插件上下文
    
    提供插件与主应用交互的接口
    """
    
    def __init__(self):
        """初始化上下文"""
        self._services: Dict[str, Any] = {}
        self._menu_actions: Dict[str, List[tuple]] = {}
        self._toolbar_actions: List[tuple] = []
        self._widgets: Dict[str, "QWidget"] = {}
        
    def register_service(self, name: str, service: Any) -> None:
        """注册服务"""
        self._services[name] = service
        
    def get_service(self, name: str) -> Optional[Any]:
        """获取服务"""
        return self._services.get(name)
        
    def add_menu_action(
        self,
        menu_path: str,
        action_name: str,
        callback: Callable,
        shortcut: Optional[str] = None,
        icon: Optional[str] = None,
    ) -> None:
        """添加菜单项"""
        if menu_path not in self._menu_actions:
            self._menu_actions[menu_path] = []
        self._menu_actions[menu_path].append((action_name, callback, shortcut, icon))
        
    def add_toolbar_action(
        self,
        action_name: str,
        callback: Callable,
        tooltip: Optional[str] = None,
        icon: Optional[str] = None,
    ) -> None:
        """添加工具栏按钮"""
        self._toolbar_actions.append((action_name, callback, tooltip, icon))
        
    def register_widget(self, name: str, widget: "QWidget") -> None:
        """注册自定义组件"""
        self._widgets[name] = widget
        
    def get_widget(self, name: str) -> Optional["QWidget"]:
        """获取自定义组件"""
        return self._widgets.get(name)


class PluginBase(ABC):
    """
    插件基类
    
    所有插件必须继承此类并实现抽象方法
    """
    
    def __init__(self):
        """初始化插件"""
        self._state = PluginState.UNLOADED
        self._context: Optional[PluginContext] = None
        self._error_message: Optional[str] = None
        
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        """
        返回插件元数据
        
        Returns:
            插件元数据对象
        """
        pass
        
    @property
    def state(self) -> PluginState:
        """获取插件状态"""
        return self._state
        
    @property
    def context(self) -> Optional[PluginContext]:
        """获取插件上下文"""
        return self._context
        
    @property
    def error_message(self) -> Optional[str]:
        """获取错误信息"""
        return self._error_message
        
    def set_context(self, context: PluginContext) -> None:
        """设置插件上下文"""
        self._context = context
        
    def load(self) -> bool:
        """
        加载插件
        
        Returns:
            是否成功加载
        """
        try:
            self.on_load()
            self._state = PluginState.LOADED
            return True
        except Exception as e:
            self._state = PluginState.ERROR
            self._error_message = str(e)
            return False
            
    def unload(self) -> bool:
        """
        卸载插件
        
        Returns:
            是否成功卸载
        """
        try:
            if self._state == PluginState.ACTIVATED:
                self.deactivate()
            self.on_unload()
            self._state = PluginState.UNLOADED
            return True
        except Exception as e:
            self._state = PluginState.ERROR
            self._error_message = str(e)
            return False
            
    def activate(self) -> bool:
        """
        激活插件
        
        Returns:
            是否成功激活
        """
        if self._state != PluginState.LOADED and self._state != PluginState.DEACTIVATED:
            return False
            
        try:
            self.on_activate()
            self._state = PluginState.ACTIVATED
            return True
        except Exception as e:
            self._state = PluginState.ERROR
            self._error_message = str(e)
            return False
            
    def deactivate(self) -> bool:
        """
        停用插件
        
        Returns:
            是否成功停用
        """
        if self._state != PluginState.ACTIVATED:
            return False
            
        try:
            self.on_deactivate()
            self._state = PluginState.DEACTIVATED
            return True
        except Exception as e:
            self._state = PluginState.ERROR
            self._error_message = str(e)
            return False
            
    # 生命周期钩子
    
    def on_load(self) -> None:
        """插件加载时调用"""
        pass
        
    def on_unload(self) -> None:
        """插件卸载时调用"""
        pass
        
    def on_activate(self) -> None:
        """插件激活时调用"""
        pass
        
    def on_deactivate(self) -> None:
        """插件停用时调用"""
        pass
        
    # 便捷方法
    
    def register_menu_action(
        self,
        menu_path: str,
        action_name: str,
        callback: Callable,
        shortcut: Optional[str] = None,
    ) -> None:
        """注册菜单项"""
        if self._context:
            self._context.add_menu_action(menu_path, action_name, callback, shortcut)
            
    def register_toolbar_action(
        self,
        action_name: str,
        callback: Callable,
        tooltip: Optional[str] = None,
    ) -> None:
        """注册工具栏按钮"""
        if self._context:
            self._context.add_toolbar_action(action_name, callback, tooltip)
            
    def get_service(self, name: str) -> Optional[Any]:
        """获取服务"""
        if self._context:
            return self._context.get_service(name)
        return None

