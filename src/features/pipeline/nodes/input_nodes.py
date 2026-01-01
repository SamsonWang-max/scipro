"""输入节点"""
from typing import Any, Dict, List, Optional
from pathlib import Path

from .base_node import BaseNode
from ..pipeline_model import PipelineNode, NodeType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class FileInputNode(BaseNode):
    """文件输入节点"""
    
    def __init__(self, pipeline_node: PipelineNode):
        """初始化文件输入节点"""
        super().__init__(pipeline_node)
        self._files: List[Path] = []
        self._load_files()
    
    def _load_files(self) -> None:
        """加载文件列表"""
        config = self._pipeline_node.config
        file_path = config.get("file_path")
        folder_path = config.get("folder_path")
        pattern = config.get("pattern", "*")
        
        if file_path:
            self._files = [Path(file_path)]
        elif folder_path:
            folder = Path(folder_path)
            if folder.exists():
                self._files = list(folder.glob(pattern))
        else:
            self._files = []
    
    def execute(self, inputs: Dict[int, Any]) -> Dict[int, Any]:
        """执行节点"""
        results = []
        
        for file_path in self._files:
            try:
                # 根据文件类型加载
                data = self._load_file(file_path)
                results.append(data)
            except Exception as e:
                logger.error(f"加载文件失败 {file_path}: {e}")
                continue
        
        return {0: results}
    
    def _load_file(self, file_path: Path) -> Any:
        """加载文件"""
        suffix = file_path.suffix.lower()
        
        if suffix in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            from PIL import Image
            return Image.open(file_path)
        elif suffix in ['.csv', '.tsv']:
            import pandas as pd
            return pd.read_csv(file_path)
        elif suffix in ['.json']:
            import json
            with open(file_path) as f:
                return json.load(f)
        else:
            # 默认作为二进制文件
            with open(file_path, 'rb') as f:
                return f.read()
    
    def get_input_ports(self) -> List[int]:
        """获取输入端口"""
        return []  # 输入节点没有输入端口
    
    def get_output_ports(self) -> List[int]:
        """获取输出端口"""
        return [0]


class DataInputNode(BaseNode):
    """数据输入节点"""
    
    def __init__(self, pipeline_node: PipelineNode):
        """初始化数据输入节点"""
        super().__init__(pipeline_node)
    
    def execute(self, inputs: Dict[int, Any]) -> Dict[int, Any]:
        """执行节点"""
        config = self._pipeline_node.config
        data_id = config.get("data_id")
        
        # TODO: 从数据管理器获取数据
        data = None
        
        return {0: data}
    
    def get_input_ports(self) -> List[int]:
        """获取输入端口"""
        return []
    
    def get_output_ports(self) -> List[int]:
        """获取输出端口"""
        return [0]


class ConstantNode(BaseNode):
    """常量节点"""
    
    def __init__(self, pipeline_node: PipelineNode):
        """初始化常量节点"""
        super().__init__(pipeline_node)
    
    def execute(self, inputs: Dict[int, Any]) -> Dict[int, Any]:
        """执行节点"""
        config = self._pipeline_node.config
        value = config.get("value")
        
        return {0: value}
    
    def get_input_ports(self) -> List[int]:
        """获取输入端口"""
        return []
    
    def get_output_ports(self) -> List[int]:
        """获取输出端口"""
        return [0]

