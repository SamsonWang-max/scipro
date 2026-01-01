"""
流水线模型
Pipeline Model

定义流水线的数据结构
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set
from enum import Enum
import uuid
from datetime import datetime


class NodeType(Enum):
    """节点类型"""
    # 输入节点
    FILE_INPUT = "file_input"
    DATA_INPUT = "data_input"
    CONSTANT = "constant"
    
    # 处理节点
    IMAGE_PROCESS = "image_process"
    FILTER = "filter"
    TRANSFORM = "transform"
    AGGREGATE = "aggregate"
    
    # 可视化节点
    IMAGE_RENDER = "image_render"
    CHART_RENDER = "chart_render"
    LAYOUT = "layout"
    
    # 输出节点
    EXPORT = "export"
    DISPLAY = "display"
    
    # 其他
    CUSTOM = "custom"


@dataclass
class PipelineNode:
    """流水线节点"""
    node_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    node_type: NodeType = NodeType.CUSTOM
    
    # 节点配置
    config: Dict[str, Any] = field(default_factory=dict)
    
    # 元数据
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # 位置（用于 UI）
    position_x: float = 0.0
    position_y: float = 0.0
    
    # 执行状态（运行时）
    _executed: bool = field(default=False, repr=False)
    _result: Any = field(default=None, repr=False)
    _error: Optional[str] = field(default=None, repr=False)
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        return self.name or self.node_type.value
    
    def reset_state(self) -> None:
        """重置执行状态"""
        self._executed = False
        self._result = None
        self._error = None


@dataclass
class PipelineEdge:
    """流水线边（数据流）"""
    edge_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_id: str = ""  # 源节点 ID
    target_id: str = ""  # 目标节点 ID
    
    # 端口信息
    source_port: int = 0  # 源端口（多输出支持）
    target_port: int = 0  # 目标端口（多输入支持）
    
    # 数据传递配置
    data_type: Optional[str] = None  # 数据类型提示
    
    # 元数据
    metadata: Dict[str, Any] = field(default_factory=dict)


class Pipeline:
    """流水线"""
    
    def __init__(self, name: str = "Pipeline"):
        """
        初始化流水线
        
        Args:
            name: 流水线名称
        """
        self.name = name
        self.nodes: Dict[str, PipelineNode] = {}
        self.edges: Dict[str, PipelineEdge] = {}
        
        # 元数据
        self.created_at: str = datetime.now().isoformat()
        self.modified_at: str = datetime.now().isoformat()
        self.version: str = "1.0"
        self.description: str = ""
        self.metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_node(self, node: PipelineNode) -> str:
        """
        添加节点
        
        Args:
            node: 节点对象
            
        Returns:
            节点 ID
        """
        self.nodes[node.node_id] = node
        self.modified_at = datetime.now().isoformat()
        return node.node_id
    
    def remove_node(self, node_id: str) -> bool:
        """
        删除节点
        
        Args:
            node_id: 节点 ID
            
        Returns:
            是否成功
        """
        if node_id not in self.nodes:
            return False
        
        # 删除相关边
        edges_to_remove = [
            edge_id for edge_id, edge in self.edges.items()
            if edge.source_id == node_id or edge.target_id == node_id
        ]
        for edge_id in edges_to_remove:
            del self.edges[edge_id]
        
        del self.nodes[node_id]
        self.modified_at = datetime.now().isoformat()
        return True
    
    def add_edge(self, edge: PipelineEdge) -> str:
        """
        添加边
        
        Args:
            edge: 边对象
            
        Returns:
            边 ID（失败返回空字符串）
        """
        # 验证节点存在
        if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
            return ""
        
        # 检查是否会形成环（简单检查）
        if self._would_create_cycle(edge):
            return ""
        
        self.edges[edge.edge_id] = edge
        self.modified_at = datetime.now().isoformat()
        return edge.edge_id
    
    def remove_edge(self, edge_id: str) -> bool:
        """
        删除边
        
        Args:
            edge_id: 边 ID
            
        Returns:
            是否成功
        """
        if edge_id in self.edges:
            del self.edges[edge_id]
            self.modified_at = datetime.now().isoformat()
            return True
        return False
    
    def _would_create_cycle(self, edge: PipelineEdge) -> bool:
        """
        检查添加边是否会形成环
        
        Args:
            edge: 要添加的边
            
        Returns:
            是否会形成环
        """
        # 使用 DFS 检查从 target 是否能到达 source
        visited = set()
        stack = [edge.target_id]
        
        while stack:
            current_id = stack.pop()
            if current_id == edge.source_id:
                return True  # 形成环
            
            if current_id in visited:
                continue
            visited.add(current_id)
            
            # 添加所有可达节点
            for e in self.edges.values():
                if e.source_id == current_id:
                    stack.append(e.target_id)
        
        return False
    
    def get_incoming_edges(self, node_id: str) -> List[PipelineEdge]:
        """获取节点的入边"""
        return [
            edge for edge in self.edges.values()
            if edge.target_id == node_id
        ]
    
    def get_outgoing_edges(self, node_id: str) -> List[PipelineEdge]:
        """获取节点的出边"""
        return [
            edge for edge in self.edges.values()
            if edge.source_id == node_id
        ]
    
    def get_input_nodes(self) -> List[PipelineNode]:
        """获取输入节点（没有入边的节点）"""
        nodes_with_inputs = {edge.target_id for edge in self.edges.values()}
        return [
            node for node_id, node in self.nodes.items()
            if node_id not in nodes_with_inputs
        ]
    
    def get_output_nodes(self) -> List[PipelineNode]:
        """获取输出节点（没有出边的节点）"""
        nodes_with_outputs = {edge.source_id for edge in self.edges.values()}
        return [
            node for node_id, node in self.nodes.items()
            if node_id not in nodes_with_outputs
        ]
    
    def validate(self) -> tuple[bool, Optional[str]]:
        """
        验证流水线
        
        Returns:
            (是否有效, 错误消息)
        """
        # 检查是否有节点
        if not self.nodes:
            return False, "流水线没有节点"
        
        # 检查是否有孤立节点（可选，可能允许）
        # 检查所有边都有效
        for edge in self.edges.values():
            if edge.source_id not in self.nodes:
                return False, f"边引用了不存在的源节点: {edge.source_id}"
            if edge.target_id not in self.nodes:
                return False, f"边引用了不存在的目标节点: {edge.target_id}"
        
        return True, None
    
    def reset_state(self) -> None:
        """重置所有节点的执行状态"""
        for node in self.nodes.values():
            node.reset_state()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
            "nodes": [
                {
                    "node_id": node.node_id,
                    "name": node.name,
                    "node_type": node.node_type.value,
                    "config": node.config,
                    "description": node.description,
                    "position_x": node.position_x,
                    "position_y": node.position_y,
                    "metadata": node.metadata,
                }
                for node in self.nodes.values()
            ],
            "edges": [
                {
                    "edge_id": edge.edge_id,
                    "source_id": edge.source_id,
                    "target_id": edge.target_id,
                    "source_port": edge.source_port,
                    "target_port": edge.target_port,
                    "data_type": edge.data_type,
                    "metadata": edge.metadata,
                }
                for edge in self.edges.values()
            ],
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Pipeline':
        """从字典创建"""
        pipeline = cls(data.get("name", "Pipeline"))
        pipeline.version = data.get("version", "1.0")
        pipeline.description = data.get("description", "")
        pipeline.created_at = data.get("created_at", datetime.now().isoformat())
        pipeline.modified_at = data.get("modified_at", datetime.now().isoformat())
        pipeline.metadata = data.get("metadata", {})
        
        # 加载节点
        for node_data in data.get("nodes", []):
            node = PipelineNode(
                node_id=node_data["node_id"],
                name=node_data.get("name", ""),
                node_type=NodeType(node_data["node_type"]),
                config=node_data.get("config", {}),
                description=node_data.get("description", ""),
                position_x=node_data.get("position_x", 0.0),
                position_y=node_data.get("position_y", 0.0),
                metadata=node_data.get("metadata", {}),
            )
            pipeline.add_node(node)
        
        # 加载边
        for edge_data in data.get("edges", []):
            edge = PipelineEdge(
                edge_id=edge_data["edge_id"],
                source_id=edge_data["source_id"],
                target_id=edge_data["target_id"],
                source_port=edge_data.get("source_port", 0),
                target_port=edge_data.get("target_port", 0),
                data_type=edge_data.get("data_type"),
                metadata=edge_data.get("metadata", {}),
            )
            pipeline.add_edge(edge)
        
        return pipeline

