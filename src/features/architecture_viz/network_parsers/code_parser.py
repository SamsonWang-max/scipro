"""代码解析器"""
import re
import ast
from typing import Optional, Any, Dict, List

from .base_parser import BaseParser
from ..network_graph import NetworkGraph, NetworkNode, NetworkEdge, NodeType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class CodeParser(BaseParser):
    """代码解析器（从代码片段解析网络结构）"""
    
    def can_parse(self, source: Any) -> bool:
        """检查是否可以解析"""
        if isinstance(source, str):
            # 检查是否包含常见的网络层定义
            patterns = [
                r'nn\.(Conv|Linear|Pool|Norm|ReLU|Dropout)',
                r'tf\.keras\.layers\.',
                r'keras\.layers\.',
            ]
            return any(re.search(pattern, source) for pattern in patterns)
        return False
    
    def parse(self, source: str) -> Optional[NetworkGraph]:
        """
        解析代码
        
        Args:
            source: Python 代码字符串
            
        Returns:
            网络图对象
        """
        try:
            graph = NetworkGraph(name="Code_Network")
            
            # 尝试使用 AST 解析
            try:
                tree = ast.parse(source)
                self._parse_ast(tree, graph)
            except SyntaxError:
                # 如果 AST 解析失败，使用正则表达式
                self._parse_regex(source, graph)
            
            # 计算层级
            graph.calculate_levels()
            
            logger.info(f"代码解析成功: {graph.name}")
            return graph
            
        except Exception as e:
            logger.error(f"解析代码失败: {e}")
            return None
    
    def _parse_ast(self, tree: ast.AST, graph: NetworkGraph) -> None:
        """使用 AST 解析"""
        # TODO: 实现 AST 解析逻辑
        pass
    
    def _parse_regex(self, code: str, graph: NetworkGraph) -> None:
        """使用正则表达式解析"""
        # PyTorch 模式
        pytorch_patterns = [
            (r'nn\.Conv2d\([^)]+\)', NodeType.CONV_2D),
            (r'nn\.Linear\([^)]+\)', NodeType.LINEAR),
            (r'nn\.MaxPool2d\([^)]+\)', NodeType.MAX_POOL),
            (r'nn\.ReLU\([^)]+\)', NodeType.RELU),
            (r'nn\.BatchNorm2d\([^)]+\)', NodeType.BATCH_NORM),
        ]
        
        node_map = {}
        node_counter = 0
        
        for pattern, node_type in pytorch_patterns:
            matches = re.finditer(pattern, code)
            for match in matches:
                node = NetworkNode(
                    name=f"layer_{node_counter}",
                    node_type=node_type,
                )
                node_id = graph.add_node(node)
                node_map[match.start()] = node_id
                node_counter += 1
        
        # 创建连接（按出现顺序）
        sorted_nodes = sorted(node_map.items())
        for i in range(len(sorted_nodes) - 1):
            edge = NetworkEdge(
                source_id=sorted_nodes[i][1],
                target_id=sorted_nodes[i+1][1],
            )
            graph.add_edge(edge)

