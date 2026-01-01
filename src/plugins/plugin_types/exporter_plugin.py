"""导出器插件"""
from typing import Any, Optional, Dict
from pathlib import Path
from abc import abstractmethod

from .base_type import BasePluginType


class ExporterPlugin(BasePluginType):
    """导出器插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "exporter"
    
    @abstractmethod
    def get_format_name(self) -> str:
        """
        获取格式名称
        
        Returns:
            格式名称（如 'custom_format'）
        """
        pass
    
    @abstractmethod
    def get_file_extension(self) -> str:
        """
        获取文件扩展名
        
        Returns:
            扩展名（如 '.xyz'）
        """
        pass
    
    @abstractmethod
    def export(self, data: Any, file_path: Path, config: Dict[str, Any]) -> bool:
        """
        导出数据
        
        Args:
            data: 要导出的数据
            file_path: 输出文件路径
            config: 导出配置
            
        Returns:
            是否成功
        """
        pass
    
    def get_export_options(self) -> Dict[str, Any]:
        """
        获取导出选项配置
        
        Returns:
            选项配置字典
        """
        return {}

