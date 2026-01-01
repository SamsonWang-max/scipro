"""
插件注册表
Plugin Registry

中央插件注册表，管理插件和扩展点
"""

from typing import Dict, List, Optional, Any, Callable, Type
from collections import defaultdict

from .base_plugin import BasePlugin
from .plugin_types import BasePluginType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PluginRegistry:
    """插件注册表"""
    
    def __init__(self):
        """初始化注册表"""
        self._plugins: Dict[str, BasePlugin] = {}
        self._plugins_by_type: Dict[str, List[BasePlugin]] = defaultdict(list)
        self._extension_points: Dict[str, List[Callable]] = defaultdict(list)
        self._hooks: Dict[str, List[Callable]] = defaultdict(list)
    
    # ==================== 插件注册 ====================
    
    def register_plugin(self, plugin: BasePlugin) -> bool:
        """
        注册插件
        
        Args:
            plugin: 插件实例
            
        Returns:
            是否成功注册
        """
        metadata = plugin.metadata
        plugin_name = metadata.name
        
        if plugin_name in self._plugins:
            logger.warning(f"插件已注册: {plugin_name}")
            return False
        
        try:
            # 注册插件
            self._plugins[plugin_name] = plugin
            
            # 按类型分类
            if isinstance(plugin, BasePluginType):
                plugin_type = plugin.plugin_type
                self._plugins_by_type[plugin_type].append(plugin)
            
            logger.info(f"插件已注册: {plugin_name} ({metadata.version})")
            return True
            
        except Exception as e:
            logger.error(f"注册插件失败 {plugin_name}: {e}")
            return False
    
    def unregister_plugin(self, plugin_name: str) -> bool:
        """
        注销插件
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            是否成功注销
        """
        if plugin_name not in self._plugins:
            return False
        
        plugin = self._plugins[plugin_name]
        
        # 从类型分类中移除
        if isinstance(plugin, BasePluginType):
            plugin_type = plugin.plugin_type
            if plugin in self._plugins_by_type[plugin_type]:
                self._plugins_by_type[plugin_type].remove(plugin)
        
        del self._plugins[plugin_name]
        logger.info(f"插件已注销: {plugin_name}")
        return True
    
    # ==================== 插件查询 ====================
    
    def get_plugin(self, name: str) -> Optional[BasePlugin]:
        """
        获取插件
        
        Args:
            name: 插件名称
            
        Returns:
            插件实例
        """
        return self._plugins.get(name)
    
    def get_plugins_by_type(self, plugin_type: str) -> List[BasePlugin]:
        """
        按类型获取插件
        
        Args:
            plugin_type: 插件类型
            
        Returns:
            插件列表
        """
        return self._plugins_by_type.get(plugin_type, []).copy()
    
    def get_all_plugins(self) -> List[BasePlugin]:
        """获取所有插件"""
        return list(self._plugins.values())
    
    def has_plugin(self, name: str) -> bool:
        """检查插件是否存在"""
        return name in self._plugins
    
    # ==================== 扩展点管理 ====================
    
    def register_extension_point(self, point_name: str, handler: Callable) -> None:
        """
        注册扩展点
        
        Args:
            point_name: 扩展点名称
            handler: 处理函数
        """
        self._extension_points[point_name].append(handler)
        logger.debug(f"注册扩展点: {point_name}")
    
    def call_extension_point(self, point_name: str, *args, **kwargs) -> List[Any]:
        """
        调用扩展点
        
        Args:
            point_name: 扩展点名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            所有处理函数的返回值列表
        """
        results = []
        handlers = self._extension_points.get(point_name, [])
        
        for handler in handlers:
            try:
                result = handler(*args, **kwargs)
                results.append(result)
            except Exception as e:
                logger.error(f"扩展点 {point_name} 执行失败: {e}")
        
        return results
    
    def unregister_extension_point(self, point_name: str, handler: Optional[Callable] = None) -> None:
        """
        注销扩展点
        
        Args:
            point_name: 扩展点名称
            handler: 处理函数（None 表示注销所有）
        """
        if point_name in self._extension_points:
            if handler:
                if handler in self._extension_points[point_name]:
                    self._extension_points[point_name].remove(handler)
            else:
                del self._extension_points[point_name]
    
    # ==================== 钩子系统 ====================
    
    def register_hook(self, hook_name: str, callback: Callable, priority: int = 100) -> None:
        """
        注册钩子
        
        Args:
            hook_name: 钩子名称
            callback: 回调函数
            priority: 优先级（数字越小越先执行）
        """
        if hook_name not in self._hooks:
            self._hooks[hook_name] = []
        
        self._hooks[hook_name].append((priority, callback))
        # 按优先级排序
        self._hooks[hook_name].sort(key=lambda x: x[0])
        
        logger.debug(f"注册钩子: {hook_name} (priority={priority})")
    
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
            for priority, callback in self._hooks[hook_name]:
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
                # 找到并移除
                self._hooks[hook_name] = [
                    (p, c) for p, c in self._hooks[hook_name]
                    if c != callback
                ]
            else:
                del self._hooks[hook_name]

