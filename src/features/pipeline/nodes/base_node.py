"""节点基类"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from ..pipeline_model import PipelineNode

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BaseNode(ABC):
    """节点基类"""
    
    def __init__(self, pipeline_node: PipelineNode):
        """
        初始化节点
        
        Args:
            pipeline_node: 流水线节点对象
        """
        self._pipeline_node = pipeline_node
    
    @abstractmethod
    def execute(self, inputs: Dict[int, Any]) -> Dict[int, Any]:
        """
        执行节点
        
        Args:
            inputs: 输入字典 {port: data}
            
        Returns:
            输出字典 {port: data}
        """
        pass
    
    @abstractmethod
    def get_input_ports(self) -> List[int]:
        """
        获取输入端口列表
        
        Returns:
            端口列表
        """
        pass
    
    @abstractmethod
    def get_output_ports(self) -> List[int]:
        """
        获取输出端口列表
        
        Returns:
            端口列表
        """
        pass
    
    def validate_config(self) -> tuple[bool, Optional[str]]:
        """
        验证配置
        
        Returns:
            (是否有效, 错误消息)
        """
        return True, None
    
    def get_config_schema(self) -> Dict[str, Any]:
        """
        获取配置模式
        
        Returns:
            配置模式字典
        """
        return {}
    
    def get_pipeline_node(self) -> PipelineNode:
        """获取流水线节点"""
        return self._pipeline_node

