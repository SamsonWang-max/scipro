"""
插件系统模块
Plugin System Module

提供完整的插件系统框架
"""

from .base_plugin import BasePlugin, PluginMetadata, PluginState
from .plugin_manager import PluginManager
from .plugin_registry import PluginRegistry

__all__ = [
    "BasePlugin",
    "PluginMetadata",
    "PluginState",
    "PluginManager",
    "PluginRegistry",
]
