"""解析器基类"""
from abc import ABC, abstractmethod
from typing import Optional
from ..network_graph import NetworkGraph

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BaseParser(ABC):
    """解析器基类"""
    
    @abstractmethod
    def parse(self, source: any) -> Optional[NetworkGraph]:
        """
        解析网络
        
        Args:
            source: 源对象（模型、文件路径、代码等）
            
        Returns:
            网络图对象（失败返回 None）
        """
        pass
    
    @abstractmethod
    def can_parse(self, source: any) -> bool:
        """
        检查是否可以解析
        
        Args:
            source: 源对象
            
        Returns:
            是否可以解析
        """
        pass

