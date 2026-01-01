"""输出节点"""
from typing import Any, Dict, List
from pathlib import Path

from .base_node import BaseNode
from ..pipeline_model import PipelineNode

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ExportNode(BaseNode):
    """导出节点"""
    
    def execute(self, inputs: Dict[int, Any]) -> Dict[int, Any]:
        """执行节点"""
        input_data = inputs.get(0)
        if input_data is None:
            return {}
        
        config = self._pipeline_node.config
        output_path = Path(config.get("output_path", "output"))
        output_format = config.get("format", "png")
        naming_pattern = config.get("naming_pattern", "output_{index:03d}")
        
        # 处理列表输入
        if isinstance(input_data, list):
            for i, item in enumerate(input_data):
                file_path = output_path / f"{naming_pattern.format(index=i)}.{output_format}"
                self._export_item(item, file_path, output_format)
        else:
            file_path = output_path / f"output.{output_format}"
            self._export_item(input_data, file_path, output_format)
        
        return {}  # 输出节点没有输出
    
    def _export_item(self, item: Any, file_path: Path, format: str) -> None:
        """导出单个项目"""
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format == "png" and hasattr(item, "save"):
                # PIL Image
                item.save(file_path)
            elif format == "csv" and hasattr(item, "to_csv"):
                # pandas DataFrame
                item.to_csv(file_path, index=False)
            else:
                # 默认保存
                with open(file_path, 'wb') as f:
                    if isinstance(item, bytes):
                        f.write(item)
                    else:
                        f.write(str(item).encode('utf-8'))
            
            logger.info(f"已导出: {file_path}")
        except Exception as e:
            logger.error(f"导出失败 {file_path}: {e}")
    
    def get_input_ports(self) -> List[int]:
        return [0]
    
    def get_output_ports(self) -> List[int]:
        return []  # 输出节点没有输出端口


class DisplayNode(BaseNode):
    """显示节点"""
    
    def execute(self, inputs: Dict[int, Any]) -> Dict[int, Any]:
        """执行节点"""
        input_data = inputs.get(0)
        if input_data is None:
            return {}
        
        # TODO: 在 UI 中显示数据
        logger.info("显示节点: 数据已准备显示")
        
        return {}  # 显示节点没有输出
    
    def get_input_ports(self) -> List[int]:
        return [0]
    
    def get_output_ports(self) -> List[int]:
        return []

