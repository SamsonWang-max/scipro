"""
网络图数据结构
Network Graph Data Structure

定义网络图的统一数据结构
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
import uuid


class NodeType(Enum):
    """节点类型"""
    # 卷积层
    CONV_1D = "conv1d"
    CONV_2D = "conv2d"
    CONV_3D = "conv3d"
    DEPTHWISE_CONV = "depthwise_conv"
    TRANSPOSE_CONV = "transpose_conv"
    
    # 全连接层
    LINEAR = "linear"
    BILINEAR = "bilinear"
    
    # 池化层
    MAX_POOL = "max_pool"
    AVG_POOL = "avg_pool"
    ADAPTIVE_POOL = "adaptive_pool"
    GLOBAL_POOL = "global_pool"
    
    # 归一化层
    BATCH_NORM = "batch_norm"
    LAYER_NORM = "layer_norm"
    GROUP_NORM = "group_norm"
    INSTANCE_NORM = "instance_norm"
    
    # 激活函数
    RELU = "relu"
    SIGMOID = "sigmoid"
    TANH = "tanh"
    GELU = "gelu"
    SWISH = "swish"
    LEAKY_RELU = "leaky_relu"
    
    # 其他
    DROPOUT = "dropout"
    FLATTEN = "flatten"
    RESHAPE = "reshape"
    CONCAT = "concat"
    ADD = "add"
    MULTIPLY = "multiply"
    
    # 特殊模块
    TRANSFORMER_BLOCK = "transformer_block"
    ATTENTION = "attention"
    RES_BLOCK = "res_block"
    DENSE_BLOCK = "dense_block"
    UNET_BLOCK = "unet_block"
    ENCODER = "encoder"
    DECODER = "decoder"
    
    # 其他
    CUSTOM = "custom"
    UNKNOWN = "unknown"


@dataclass
class NetworkNode:
    """网络节点（层/模块）"""
    node_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    node_type: NodeType = NodeType.UNKNOWN
    
    # 参数
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # 输入/输出尺寸
    input_shape: Optional[Tuple[int, ...]] = None  # (C, H, W) 或 (B, C, H, W)
    output_shape: Optional[Tuple[int, ...]] = None
    
    # 计算信息
    param_count: int = 0  # 参数量
    flops: int = 0  # 计算量（FLOPs）
    
    # 层级信息
    level: int = 0  # 层级深度
    parent_id: Optional[str] = None  # 父节点 ID
    
    # 元数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        if self.name:
            return self.name
        return self.node_type.value
    
    def get_description(self) -> str:
        """获取描述"""
        desc_parts = [self.get_display_name()]
        
        # 添加关键参数
        if self.node_type in [NodeType.CONV_1D, NodeType.CONV_2D, NodeType.CONV_3D]:
            if "out_channels" in self.parameters:
                desc_parts.append(f"out={self.parameters['out_channels']}")
            if "kernel_size" in self.parameters:
                desc_parts.append(f"k={self.parameters['kernel_size']}")
        
        return " ".join(desc_parts)


@dataclass
class NetworkEdge:
    """网络边（连接）"""
    edge_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_id: str = ""  # 源节点 ID
    target_id: str = ""  # 目标节点 ID
    
    # 数据尺寸
    data_shape: Optional[Tuple[int, ...]] = None
    
    # 连接信息
    source_port: int = 0  # 源端口（多输出支持）
    target_port: int = 0  # 目标端口（多输入支持）
    
    # 元数据
    metadata: Dict[str, Any] = field(default_factory=dict)


class NetworkGraph:
    """网络图"""
    
    def __init__(self, name: str = "Network"):
        """
        初始化网络图
        
        Args:
            name: 网络名称
        """
        self.name = name
        self.nodes: Dict[str, NetworkNode] = {}
        self.edges: Dict[str, NetworkEdge] = {}
        self.input_nodes: List[str] = []  # 输入节点 ID 列表
        self.output_nodes: List[str] = []  # 输出节点 ID 列表
    
    def add_node(self, node: NetworkNode) -> str:
        """
        添加节点
        
        Args:
            node: 节点对象
            
        Returns:
            节点 ID
        """
        self.nodes[node.node_id] = node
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
        
        # 删除节点
        del self.nodes[node_id]
        
        # 从输入/输出节点列表中移除
        if node_id in self.input_nodes:
            self.input_nodes.remove(node_id)
        if node_id in self.output_nodes:
            self.output_nodes.remove(node_id)
        
        return True
    
    def add_edge(self, edge: NetworkEdge) -> str:
        """
        添加边
        
        Args:
            edge: 边对象
            
        Returns:
            边 ID
        """
        # 验证节点存在
        if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
            return ""
        
        self.edges[edge.edge_id] = edge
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
            return True
        return False
    
    def get_node(self, node_id: str) -> Optional[NetworkNode]:
        """获取节点"""
        return self.nodes.get(node_id)
    
    def get_edge(self, edge_id: str) -> Optional[NetworkEdge]:
        """获取边"""
        return self.edges.get(edge_id)
    
    def get_incoming_edges(self, node_id: str) -> List[NetworkEdge]:
        """获取节点的入边"""
        return [
            edge for edge in self.edges.values()
            if edge.target_id == node_id
        ]
    
    def get_outgoing_edges(self, node_id: str) -> List[NetworkEdge]:
        """获取节点的出边"""
        return [
            edge for edge in self.edges.values()
            if edge.source_id == node_id
        ]
    
    def get_children(self, node_id: str) -> List[NetworkNode]:
        """获取子节点"""
        children_ids = [
            edge.target_id for edge in self.get_outgoing_edges(node_id)
        ]
        return [self.nodes[nid] for nid in children_ids if nid in self.nodes]
    
    def get_parents(self, node_id: str) -> List[NetworkNode]:
        """获取父节点"""
        parent_ids = [
            edge.source_id for edge in self.get_incoming_edges(node_id)
        ]
        return [self.nodes[pid] for pid in parent_ids if pid in self.nodes]
    
    def calculate_levels(self) -> None:
        """计算节点层级"""
        # 使用 BFS 计算层级
        for node_id in self.input_nodes:
            self.nodes[node_id].level = 0
        
        visited = set(self.input_nodes)
        queue = list(self.input_nodes)
        
        while queue:
            current_id = queue.pop(0)
            current_level = self.nodes[current_id].level
            
            for child in self.get_children(current_id):
                if child.node_id not in visited:
                    child.level = current_level + 1
                    visited.add(child.node_id)
                    queue.append(child.node_id)
    
    def get_total_params(self) -> int:
        """获取总参数量"""
        return sum(node.param_count for node in self.nodes.values())
    
    def get_total_flops(self) -> int:
        """获取总计算量"""
        return sum(node.flops for node in self.nodes.values())
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "nodes": [
                {
                    "node_id": node.node_id,
                    "name": node.name,
                    "node_type": node.node_type.value,
                    "parameters": node.parameters,
                    "input_shape": node.input_shape,
                    "output_shape": node.output_shape,
                    "param_count": node.param_count,
                    "flops": node.flops,
                    "level": node.level,
                    "parent_id": node.parent_id,
                    "metadata": node.metadata,
                }
                for node in self.nodes.values()
            ],
            "edges": [
                {
                    "edge_id": edge.edge_id,
                    "source_id": edge.source_id,
                    "target_id": edge.target_id,
                    "data_shape": edge.data_shape,
                    "source_port": edge.source_port,
                    "target_port": edge.target_port,
                    "metadata": edge.metadata,
                }
                for edge in self.edges.values()
            ],
            "input_nodes": self.input_nodes,
            "output_nodes": self.output_nodes,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NetworkGraph':
        """从字典创建"""
        graph = cls(data.get("name", "Network"))
        
        # 加载节点
        for node_data in data.get("nodes", []):
            node = NetworkNode(
                node_id=node_data["node_id"],
                name=node_data.get("name", ""),
                node_type=NodeType(node_data["node_type"]),
                parameters=node_data.get("parameters", {}),
                input_shape=tuple(node_data["input_shape"]) if node_data.get("input_shape") else None,
                output_shape=tuple(node_data["output_shape"]) if node_data.get("output_shape") else None,
                param_count=node_data.get("param_count", 0),
                flops=node_data.get("flops", 0),
                level=node_data.get("level", 0),
                parent_id=node_data.get("parent_id"),
                metadata=node_data.get("metadata", {}),
            )
            graph.add_node(node)
        
        # 加载边
        for edge_data in data.get("edges", []):
            edge = NetworkEdge(
                edge_id=edge_data["edge_id"],
                source_id=edge_data["source_id"],
                target_id=edge_data["target_id"],
                data_shape=tuple(edge_data["data_shape"]) if edge_data.get("data_shape") else None,
                source_port=edge_data.get("source_port", 0),
                target_port=edge_data.get("target_port", 0),
                metadata=edge_data.get("metadata", {}),
            )
            graph.add_edge(edge)
        
        graph.input_nodes = data.get("input_nodes", [])
        graph.output_nodes = data.get("output_nodes", [])
        
        return graph

