"""
插件基类
Base Plugin

定义插件的基础接口
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PluginState(Enum):
    """插件状态"""
    UNLOADED = "unloaded"      # 未加载
    LOADED = "loaded"          # 已加载
    ACTIVATED = "activated"    # 已激活
    DEACTIVATED = "deactivated"  # 已停用
    ERROR = "error"            # 错误


@dataclass
class PluginMetadata:
    """插件元数据"""
    name: str                  # 插件名称（唯一标识）
    version: str               # 版本号
    description: str           # 描述
    author: str                # 作者
    email: str = ""            # 邮箱
    website: str = ""          # 网站
    dependencies: List[str] = field(default_factory=list)  # 依赖插件
    min_app_version: str = "1.0.0"  # 最小应用版本
    max_app_version: str = ""  # 最大应用版本（可选）
    license: str = "MIT"       # 许可证
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "email": self.email,
            "website": self.website,
            "dependencies": self.dependencies,
            "min_app_version": self.min_app_version,
            "max_app_version": self.max_app_version,
            "license": self.license,
        }


class BasePlugin(ABC):
    """插件基类"""
    
    def __init__(self):
        """初始化插件"""
        self._state = PluginState.UNLOADED
        self._context: Optional[Any] = None
        self._error_message: Optional[str] = None
        self._hooks: Dict[str, List[Callable]] = {}
        self._config: Dict[str, Any] = {}
    
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        """插件元数据（必须实现）"""
        pass
    
    @property
    def state(self) -> PluginState:
        """插件状态"""
        return self._state
    
    @property
    def context(self) -> Optional[Any]:
        """插件上下文"""
        return self._context
    
    @property
    def error_message(self) -> Optional[str]:
        """错误消息"""
        return self._error_message
    
    @property
    def config(self) -> Dict[str, Any]:
        """插件配置"""
        return self._config.copy()
    
    def set_context(self, context: Any) -> None:
        """设置插件上下文"""
        self._context = context
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置插件配置"""
        self._config.update(config)
        self.configure(config)
    
    # ==================== 生命周期方法 ====================
    
    def activate(self) -> bool:
        """
        激活插件
        
        Returns:
            是否成功激活
        """
        if self._state not in [PluginState.LOADED, PluginState.DEACTIVATED]:
            logger.warning(f"插件 {self.metadata.name} 状态不正确，无法激活")
            return False
        
        try:
            self._state = PluginState.ACTIVATED
            self.on_activate()
            logger.info(f"插件 {self.metadata.name} 已激活")
            return True
        except Exception as e:
            self._state = PluginState.ERROR
            self._error_message = str(e)
            logger.error(f"插件 {self.metadata.name} 激活失败: {e}")
            return False
    
    def deactivate(self) -> bool:
        """
        停用插件
        
        Returns:
            是否成功停用
        """
        if self._state != PluginState.ACTIVATED:
            return True
        
        try:
            self._state = PluginState.DEACTIVATED
            self.on_deactivate()
            logger.info(f"插件 {self.metadata.name} 已停用")
            return True
        except Exception as e:
            self._state = PluginState.ERROR
            self._error_message = str(e)
            logger.error(f"插件 {self.metadata.name} 停用失败: {e}")
            return False
    
    def configure(self, config: Dict[str, Any]) -> None:
        """
        配置插件
        
        Args:
            config: 配置字典
        """
        self._config.update(config)
        self.on_configure(config)
    
    # ==================== 生命周期钩子（子类可重写）====================
    
    def on_activate(self) -> None:
        """激活时调用（子类重写）"""
        pass
    
    def on_deactivate(self) -> None:
        """停用时调用（子类重写）"""
        pass
    
    def on_configure(self, config: Dict[str, Any]) -> None:
        """配置时调用（子类重写）"""
        pass
    
    # ==================== 钩子系统 ====================
    
    def register_hook(self, hook_name: str, callback: Callable) -> None:
        """
        注册钩子
        
        Args:
            hook_name: 钩子名称
            callback: 回调函数
        """
        if hook_name not in self._hooks:
            self._hooks[hook_name] = []
        self._hooks[hook_name].append(callback)
        logger.debug(f"插件 {self.metadata.name} 注册钩子: {hook_name}")
    
    def call_hook(self, hook_name: str, *args, **kwargs) -> List[Any]:
        """
        调用钩子
        
        Args:
            hook_name: 钩子名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            所有回调函数的返回值列表
        """
        results = []
        if hook_name in self._hooks:
            for callback in self._hooks[hook_name]:
                try:
                    result = callback(*args, **kwargs)
                    results.append(result)
                except Exception as e:
                    logger.error(f"钩子 {hook_name} 执行失败: {e}")
        return results
    
    def unregister_hook(self, hook_name: str, callback: Optional[Callable] = None) -> None:
        """
        注销钩子
        
        Args:
            hook_name: 钩子名称
            callback: 回调函数（None 表示注销所有）
        """
        if hook_name in self._hooks:
            if callback:
                if callback in self._hooks[hook_name]:
                    self._hooks[hook_name].remove(callback)
            else:
                del self._hooks[hook_name]
    
    # ==================== 便捷方法 ====================
    
    def get_api(self, api_name: str) -> Optional[Any]:
        """获取 API"""
        if self._context:
            return self._context.get_api(api_name)
        return None
    
    def log_info(self, message: str) -> None:
        """记录信息日志"""
        logger.info(f"[{self.metadata.name}] {message}")
    
    def log_warning(self, message: str) -> None:
        """记录警告日志"""
        logger.warning(f"[{self.metadata.name}] {message}")
    
    def log_error(self, message: str) -> None:
        """记录错误日志"""
        logger.error(f"[{self.metadata.name}] {message}")

