"""
配置 API
Config API

提供对配置系统的访问
"""

from typing import Any, Optional, Dict
from pathlib import Path


class ConfigAPI:
    """配置 API"""
    
    def __init__(self, config_manager: Optional[Any] = None):
        """
        初始化配置 API
        
        Args:
            config_manager: 配置管理器实例
        """
        self._config_manager = config_manager
        self._plugin_configs: Dict[str, Dict[str, Any]] = {}
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键（支持点号分隔，如 "plugin.my_plugin.setting"）
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split(".")
        
        if keys[0] == "plugin":
            # 插件配置
            plugin_name = keys[1] if len(keys) > 1 else ""
            if plugin_name in self._plugin_configs:
                config = self._plugin_configs[plugin_name]
                if len(keys) > 2:
                    for k in keys[2:]:
                        if isinstance(config, dict) and k in config:
                            config = config[k]
                        else:
                            return default
                return config
        
        # 全局配置
        if self._config_manager:
            # TODO: 从配置管理器获取
            pass
        
        return default
    
    def set_config(self, key: str, value: Any) -> None:
        """
        设置配置值
        
        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split(".")
        
        if keys[0] == "plugin":
            plugin_name = keys[1] if len(keys) > 1 else ""
            if plugin_name:
                if plugin_name not in self._plugin_configs:
                    self._plugin_configs[plugin_name] = {}
                
                config = self._plugin_configs[plugin_name]
                if len(keys) > 2:
                    for k in keys[2:-1]:
                        if k not in config:
                            config[k] = {}
                        config = config[k]
                    config[keys[-1]] = value
                else:
                    self._plugin_configs[plugin_name] = value
    
    def get_plugin_config(self, plugin_name: str) -> Dict[str, Any]:
        """
        获取插件配置
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            配置字典
        """
        return self._plugin_configs.get(plugin_name, {}).copy()
    
    def set_plugin_config(self, plugin_name: str, config: Dict[str, Any]) -> None:
        """
        设置插件配置
        
        Args:
            plugin_name: 插件名称
            config: 配置字典
        """
        self._plugin_configs[plugin_name] = config.copy()
    
    def save_config(self, plugin_name: Optional[str] = None) -> bool:
        """
        保存配置
        
        Args:
            plugin_name: 插件名称（None 表示保存所有）
            
        Returns:
            是否成功
        """
        # TODO: 持久化配置
        return True
    
    def load_config(self, plugin_name: Optional[str] = None) -> bool:
        """
        加载配置
        
        Args:
            plugin_name: 插件名称（None 表示加载所有）
            
        Returns:
            是否成功
        """
        # TODO: 从文件加载配置
        return True

