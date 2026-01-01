"""渲染器插件"""
from typing import Any, Optional, Dict, List
from abc import abstractmethod

from .base_type import BasePluginType


class RendererPlugin(BasePluginType):
    """渲染器插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "renderer"
    
    @abstractmethod
    def get_supported_types(self) -> List[str]:
        """
        获取支持的渲染类型
        
        Returns:
            类型列表（如 ['custom_chart', 'network_graph']）
        """
        pass
    
    @abstractmethod
    def render(self, data: Any, config: Dict[str, Any]) -> Any:
        """
        渲染数据
        
        Args:
            data: 要渲染的数据
            config: 渲染配置
            
        Returns:
            渲染结果（QPixmap、QImage 等）
        """
        pass
    
    def validate_config(self, config: Dict[str, Any]):
        """
        验证配置
        
        Args:
            config: 配置字典
            
        Returns:
            tuple[bool, Optional[str]]: (是否有效, 错误消息)
        """
        return True, None

