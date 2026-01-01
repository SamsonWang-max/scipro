"""图像滤镜插件"""
from typing import Any, Optional, Dict
import numpy as np
from abc import abstractmethod

from .base_type import BasePluginType


class FilterPlugin(BasePluginType):
    """图像滤镜插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "filter"
    
    @abstractmethod
    def get_filter_name(self) -> str:
        """获取滤镜名称"""
        pass
    
    @abstractmethod
    def apply(self, image: np.ndarray, params: Dict[str, Any]) -> np.ndarray:
        """
        应用滤镜
        
        Args:
            image: 输入图像（NumPy 数组）
            params: 滤镜参数
            
        Returns:
            处理后的图像
        """
        pass
    
    def get_parameters(self) -> Dict[str, Dict[str, Any]]:
        """
        获取滤镜参数定义
        
        Returns:
            参数定义字典 {参数名: {类型, 默认值, 范围, ...}}
        """
        return {}
    
    def validate_parameters(self, params: Dict[str, Any]):
        """
        验证参数
        
        Args:
            params: 参数字典
            
        Returns:
            (是否有效, 错误消息)
        """
        return True, None

