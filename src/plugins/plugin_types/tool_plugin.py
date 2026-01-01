"""工具插件"""
from typing import Optional, Dict, Any
from abc import abstractmethod

from .base_type import BasePluginType


class ToolPlugin(BasePluginType):
    """工具插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "tool"
    
    @abstractmethod
    def get_tool_name(self) -> str:
        """获取工具名称"""
        pass
    
    @abstractmethod
    def get_tool_icon(self) -> Optional[str]:
        """
        获取工具图标路径
        
        Returns:
            图标路径或图标名称
        """
        pass
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """
        执行工具
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            执行结果
        """
        pass
    
    def get_tool_menu_path(self) -> Optional[str]:
        """
        获取工具菜单路径
        
        Returns:
            菜单路径（如 "工具/分析"）
        """
        return "工具"

