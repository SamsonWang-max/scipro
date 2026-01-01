"""数据加载器插件"""
from typing import Any, Optional, List, Dict
from pathlib import Path
from abc import abstractmethod

from .base_type import BasePluginType


class DataLoaderPlugin(BasePluginType):
    """数据加载器插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "data_loader"
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """
        获取支持的文件格式
        
        Returns:
            格式列表（如 ['.xyz', '.abc']）
        """
        pass
    
    @abstractmethod
    def can_load(self, file_path: Path) -> bool:
        """
        检查是否可以加载文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否可以加载
        """
        pass
    
    @abstractmethod
    def load(self, file_path: Path, **kwargs) -> Any:
        """
        加载数据
        
        Args:
            file_path: 文件路径
            **kwargs: 额外参数
            
        Returns:
            加载的数据对象
        """
        pass
    
    def get_metadata(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        获取文件元数据
        
        Args:
            file_path: 文件路径
            
        Returns:
            元数据字典
        """
        return None
    
    def validate_file(self, file_path: Path):
        """
        验证文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            (bool, Optional[str]): (是否有效, 错误消息)
        """
        if not file_path.exists():
            return False, "文件不存在"
        return True, None

