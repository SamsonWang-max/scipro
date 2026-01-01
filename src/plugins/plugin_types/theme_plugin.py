"""主题插件"""
from typing import Dict, Any, Optional
from abc import abstractmethod

from .base_type import BasePluginType


class ThemePlugin(BasePluginType):
    """主题插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "theme"
    
    @abstractmethod
    def get_theme_name(self) -> str:
        """获取主题名称"""
        pass
    
    @abstractmethod
    def get_theme_config(self) -> Dict[str, Any]:
        """
        获取主题配置
        
        Returns:
            主题配置字典
        """
        pass
    
    def apply_theme(self, app) -> None:
        """
        应用主题到应用程序
        
        Args:
            app: QApplication 实例
        """
        config = self.get_theme_config()
        # TODO: 应用主题配置
        pass

