"""插件类型基类"""
from abc import ABC, abstractmethod
from typing import Optional
from ..base_plugin import BasePlugin


class BasePluginType(BasePlugin, ABC):
    """插件类型基类"""
    
    @property
    @abstractmethod
    def plugin_type(self) -> str:
        """插件类型标识"""
        pass
    
    def validate(self) -> bool:
        """
        验证插件
        
        Returns:
            是否有效
        """
        return True

