"""
插件管理器
Plugin Manager

管理插件的发现、加载、卸载和生命周期
"""

import importlib
import importlib.util
import sys
import json
from pathlib import Path
from typing import Dict, List, Optional, Type, Set, Any
from packaging import version

from .base_plugin import BasePlugin, PluginState, PluginMetadata
from .plugin_registry import PluginRegistry

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PluginContext:
    """插件上下文"""
    
    def __init__(self, apis: Dict[str, Any]):
        """
        初始化插件上下文
        
        Args:
            apis: API 字典
        """
        self._apis = apis
    
    def get_api(self, api_name: str) -> Optional[Any]:
        """
        获取 API
        
        Args:
            api_name: API 名称
            
        Returns:
            API 对象
        """
        return self._apis.get(api_name)


class PluginManager:
    """插件管理器"""
    
    def __init__(
        self,
        plugin_dirs: Optional[List[Path]] = None,
        app_version: str = "1.0.0"
    ):
        """
        初始化插件管理器
        
        Args:
            plugin_dirs: 插件目录列表
            app_version: 应用版本
        """
        self._plugin_registry = PluginRegistry()
        self._plugins: Dict[str, BasePlugin] = {}
        self._plugin_classes: Dict[str, Type[BasePlugin]] = {}
        self._plugin_dirs = plugin_dirs or [
            Path(__file__).parent / "builtin",
            Path.home() / ".scivis" / "plugins",
        ]
        self._app_version = app_version
        self._enabled_plugins: Set[str] = set()
        self._plugin_configs: Dict[str, Dict[str, Any]] = {}
        
        # 确保目录存在
        for plugin_dir in self._plugin_dirs:
            plugin_dir.mkdir(parents=True, exist_ok=True)
        
        # 插件上下文（待设置）
        self._context: Optional[PluginContext] = None
        
        logger.info("插件管理器初始化完成")
    
    def set_context(self, apis: Dict[str, Any]) -> None:
        """
        设置插件上下文
        
        Args:
            apis: API 字典
        """
        self._context = PluginContext(apis)
        # 为已加载的插件设置上下文
        for plugin in self._plugins.values():
            plugin.set_context(self._context)
    
    # ==================== 插件发现 ====================
    
    def discover_plugins(self) -> List[str]:
        """
        发现所有可用插件
        
        Returns:
            发现的插件名称列表
        """
        discovered = []
        
        for plugin_dir in self._plugin_dirs:
            if not plugin_dir.exists():
                continue
            
            logger.debug(f"扫描插件目录: {plugin_dir}")
            
            # 遍历目录
            for item in plugin_dir.iterdir():
                if item.is_dir() and not item.name.startswith("_") and not item.name.startswith("."):
                    plugin_file = item / "plugin.py"
                    if plugin_file.exists():
                        try:
                            plugin_class = self._load_plugin_class(plugin_file, item.name)
                            if plugin_class:
                                self._plugin_classes[item.name] = plugin_class
                                discovered.append(item.name)
                                logger.info(f"发现插件: {item.name}")
                        except Exception as e:
                            logger.warning(f"加载插件类失败 {item.name}: {e}")
        
        return discovered
    
    def _load_plugin_class(
        self,
        plugin_file: Path,
        plugin_name: str
    ) -> Optional[Type[BasePlugin]]:
        """
        从文件加载插件类
        
        Args:
            plugin_file: 插件文件路径
            plugin_name: 插件名称
            
        Returns:
            插件类
        """
        # 动态导入模块
        module_name = f"plugins.{plugin_name}"
        
        try:
            spec = importlib.util.spec_from_file_location(module_name, plugin_file)
            if spec is None or spec.loader is None:
                return None
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # 查找继承自 BasePlugin 的类
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and
                    issubclass(attr, BasePlugin) and
                    attr is not BasePlugin):
                    return attr
            
        except Exception as e:
            logger.error(f"加载插件类失败 {plugin_name}: {e}")
        
        return None
    
    # ==================== 插件加载 ====================
    
    def load_plugin(self, name: str, force_reload: bool = False) -> bool:
        """
        加载插件
        
        Args:
            name: 插件名称
            force_reload: 是否强制重新加载
            
        Returns:
            是否成功加载
        """
        if name in self._plugins and not force_reload:
            logger.warning(f"插件已加载: {name}")
            return True
        
        if name not in self._plugin_classes:
            logger.error(f"未找到插件: {name}")
            return False
        
        # 检查依赖
        plugin_class = self._plugin_classes[name]
        temp_plugin = plugin_class()
        metadata = temp_plugin.metadata
        
        if not self._check_dependencies(metadata):
            logger.error(f"插件 {name} 依赖检查失败")
            return False
        
        # 检查版本兼容性
        if not self._check_version_compatibility(metadata):
            logger.error(f"插件 {name} 版本不兼容")
            return False
        
        try:
            # 创建插件实例
            if name in self._plugins and force_reload:
                self.unload_plugin(name)
            
            plugin = plugin_class()
            plugin.set_context(self._context)
            
            # 加载配置
            config = self._plugin_configs.get(name, {})
            plugin.set_config(config)
            
            # 注册到注册表
            self._plugin_registry.register_plugin(plugin)
            
            self._plugins[name] = plugin
            logger.info(f"插件加载成功: {name}")
            return True
            
        except Exception as e:
            logger.exception(f"加载插件时发生错误 {name}: {e}")
            return False
    
    def unload_plugin(self, name: str) -> bool:
        """
        卸载插件
        
        Args:
            name: 插件名称
            
        Returns:
            是否成功卸载
        """
        if name not in self._plugins:
            return True
        
        plugin = self._plugins[name]
        
        try:
            # 先停用
            if plugin.state == PluginState.ACTIVATED:
                plugin.deactivate()
            
            # 从注册表注销
            self._plugin_registry.unregister_plugin(name)
            
            # 移除插件
            del self._plugins[name]
            
            if name in self._enabled_plugins:
                self._enabled_plugins.remove(name)
            
            logger.info(f"插件卸载成功: {name}")
            return True
            
        except Exception as e:
            logger.exception(f"卸载插件时发生错误 {name}: {e}")
            return False
    
    # ==================== 插件激活/停用 ====================
    
    def activate_plugin(self, name: str) -> bool:
        """
        激活插件
        
        Args:
            name: 插件名称
            
        Returns:
            是否成功激活
        """
        if name not in self._plugins:
            if not self.load_plugin(name):
                return False
        
        plugin = self._plugins[name]
        
        if plugin.activate():
            self._enabled_plugins.add(name)
            self._save_enabled_plugins()
            return True
        
        return False
    
    def deactivate_plugin(self, name: str) -> bool:
        """
        停用插件
        
        Args:
            name: 插件名称
            
        Returns:
            是否成功停用
        """
        if name not in self._plugins:
            return True
        
        plugin = self._plugins[name]
        
        if plugin.deactivate():
            if name in self._enabled_plugins:
                self._enabled_plugins.remove(name)
            self._save_enabled_plugins()
            return True
        
        return False
    
    # ==================== 依赖和版本检查 ====================
    
    def _check_dependencies(self, metadata: PluginMetadata) -> bool:
        """
        检查插件依赖
        
        Args:
            metadata: 插件元数据
            
        Returns:
            是否满足依赖
        """
        for dep_name in metadata.dependencies:
            if dep_name not in self._plugins:
                logger.warning(f"缺少依赖插件: {dep_name}")
                # 尝试加载依赖
                if not self.load_plugin(dep_name):
                    return False
        return True
    
    def _check_version_compatibility(self, metadata: PluginMetadata) -> bool:
        """
        检查版本兼容性
        
        Args:
            metadata: 插件元数据
            
        Returns:
            是否兼容
        """
        try:
            # 检查最小版本
            if metadata.min_app_version:
                if version.parse(self._app_version) < version.parse(metadata.min_app_version):
                    return False
            
            # 检查最大版本
            if metadata.max_app_version:
                if version.parse(self._app_version) > version.parse(metadata.max_app_version):
                    return False
        except Exception as e:
            logger.warning(f"版本检查失败: {e}")
            return True  # 检查失败时允许加载
        
        return True
    
    # ==================== 配置管理 ====================
    
    def get_plugin_config(self, plugin_name: str) -> Dict[str, Any]:
        """获取插件配置"""
        return self._plugin_configs.get(plugin_name, {}).copy()
    
    def set_plugin_config(self, plugin_name: str, config: Dict[str, Any]) -> None:
        """设置插件配置"""
        self._plugin_configs[plugin_name] = config.copy()
        if plugin_name in self._plugins:
            self._plugins[plugin_name].set_config(config)
        self._save_plugin_configs()
    
    def _save_plugin_configs(self) -> None:
        """保存插件配置"""
        try:
            config_file = Path.home() / ".scivis" / "plugin_configs.json"
            config_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(self._plugin_configs, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"保存插件配置失败: {e}")
    
    def _load_plugin_configs(self) -> None:
        """加载插件配置"""
        try:
            config_file = Path.home() / ".scivis" / "plugin_configs.json"
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    self._plugin_configs = json.load(f)
        except Exception as e:
            logger.warning(f"加载插件配置失败: {e}")
    
    def _save_enabled_plugins(self) -> None:
        """保存启用的插件列表"""
        try:
            enabled_file = Path.home() / ".scivis" / "enabled_plugins.json"
            enabled_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(enabled_file, 'w', encoding='utf-8') as f:
                json.dump(list(self._enabled_plugins), f, indent=2)
        except Exception as e:
            logger.error(f"保存启用插件列表失败: {e}")
    
    def _load_enabled_plugins(self) -> None:
        """加载启用的插件列表"""
        try:
            enabled_file = Path.home() / ".scivis" / "enabled_plugins.json"
            if enabled_file.exists():
                with open(enabled_file, 'r', encoding='utf-8') as f:
                    enabled_list = json.load(f)
                    self._enabled_plugins = set(enabled_list)
        except Exception as e:
            logger.warning(f"加载启用插件列表失败: {e}")
    
    # ==================== 查询方法 ====================
    
    def get_plugin(self, name: str) -> Optional[BasePlugin]:
        """获取插件"""
        return self._plugins.get(name)
    
    def get_plugin_metadata(self, name: str) -> Optional[PluginMetadata]:
        """获取插件元数据"""
        if name in self._plugins:
            return self._plugins[name].metadata
        elif name in self._plugin_classes:
            try:
                temp_plugin = self._plugin_classes[name]()
                return temp_plugin.metadata
            except Exception:
                pass
        return None
    
    def get_registry(self) -> PluginRegistry:
        """获取插件注册表"""
        return self._plugin_registry
    
    def get_all_plugins(self) -> List[BasePlugin]:
        """获取所有已加载的插件"""
        return list(self._plugins.values())
    
    def get_available_plugins(self) -> List[str]:
        """获取所有可用插件"""
        return list(self._plugin_classes.keys())
    
    def is_plugin_loaded(self, name: str) -> bool:
        """检查插件是否已加载"""
        return name in self._plugins
    
    def is_plugin_active(self, name: str) -> bool:
        """检查插件是否已激活"""
        return name in self._enabled_plugins
    
    def load_enabled_plugins(self) -> None:
        """加载所有启用的插件"""
        self._load_enabled_plugins()
        for name in self._enabled_plugins:
            self.activate_plugin(name)
    
    def reload_plugin(self, name: str) -> bool:
        """
        热重载插件
        
        Args:
            name: 插件名称
            
        Returns:
            是否成功
        """
        if name in self._plugins:
            was_active = name in self._enabled_plugins
            self.unload_plugin(name)
        
        # 重新发现和加载
        self._plugin_classes.pop(name, None)
        self.discover_plugins()
        
        if self.load_plugin(name):
            if was_active:
                return self.activate_plugin(name)
            return True
        
        return False
