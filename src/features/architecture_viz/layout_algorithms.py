"""
布局算法
Layout Algorithms

网络图的自动布局算法
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math

from .network_graph import NetworkGraph, NetworkNode

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class NodePosition:
    """节点位置"""
    node_id: str
    x: float
    y: float
    width: float = 120.0
    height: float = 60.0


class LayoutAlgorithm:
    """布局算法基类"""
    
    def layout(self, graph: NetworkGraph, node_sizes: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, NodePosition]:
        """
        计算布局
        
        Args:
            graph: 网络图
            node_sizes: 节点尺寸字典 {node_id: (width, height)}
            
        Returns:
            节点位置字典 {node_id: NodePosition}
        """
        raise NotImplementedError


class HierarchicalLayout(LayoutAlgorithm):
    """层级布局（从上到下）"""
    
    def __init__(
        self,
        level_spacing: float = 150.0,
        node_spacing: float = 100.0,
        horizontal_center: bool = True
    ):
        """
        初始化层级布局
        
        Args:
            level_spacing: 层级间距
            node_spacing: 节点间距
            horizontal_center: 是否水平居中
        """
        self._level_spacing = level_spacing
        self._node_spacing = node_spacing
        self._horizontal_center = horizontal_center
    
    def layout(self, graph: NetworkGraph, node_sizes: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, NodePosition]:
        """计算层级布局"""
        if node_sizes is None:
            node_sizes = {}
        
        # 计算层级
        graph.calculate_levels()
        
        # 按层级分组节点
        levels: Dict[int, List[NetworkNode]] = {}
        for node in graph.nodes.values():
            level = node.level
            if level not in levels:
                levels[level] = []
            levels[level].append(node)
        
        # 计算每层的节点位置
        positions = {}
        max_level = max(levels.keys()) if levels else 0
        
        for level in sorted(levels.keys()):
            nodes = levels[level]
            y = level * self._level_spacing
            
            # 计算总宽度
            total_width = sum(
                node_sizes.get(node.node_id, (120, 60))[0] + self._node_spacing
                for node in nodes
            ) - self._node_spacing
            
            # 起始 X 坐标（居中）
            if self._horizontal_center:
                start_x = -total_width / 2
            else:
                start_x = 0
            
            # 放置节点
            current_x = start_x
            for node in nodes:
                width, height = node_sizes.get(node.node_id, (120, 60))
                
                positions[node.node_id] = NodePosition(
                    node_id=node.node_id,
                    x=current_x,
                    y=y,
                    width=width,
                    height=height,
                )
                
                current_x += width + self._node_spacing
        
        return positions


class ForceDirectedLayout(LayoutAlgorithm):
    """力导向布局"""
    
    def __init__(
        self,
        iterations: int = 100,
        repulsion_strength: float = 1000.0,
        attraction_strength: float = 0.1,
        damping: float = 0.9
    ):
        """
        初始化力导向布局
        
        Args:
            iterations: 迭代次数
            repulsion_strength: 排斥力强度
            attraction_strength: 吸引力强度
            damping: 阻尼系数
        """
        self._iterations = iterations
        self._repulsion_strength = repulsion_strength
        self._attraction_strength = attraction_strength
        self._damping = damping
    
    def layout(self, graph: NetworkGraph, node_sizes: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, NodePosition]:
        """计算力导向布局"""
        if node_sizes is None:
            node_sizes = {}
        
        import random
        
        # 初始化位置（随机）
        positions = {}
        velocities = {}
        
        for node_id in graph.nodes.keys():
            positions[node_id] = {
                'x': random.uniform(-500, 500),
                'y': random.uniform(-500, 500),
            }
            velocities[node_id] = {'x': 0, 'y': 0}
        
        # 迭代更新位置
        for iteration in range(self._iterations):
            forces = {node_id: {'x': 0, 'y': 0} for node_id in graph.nodes.keys()}
            
            # 计算排斥力（所有节点对）
            node_list = list(graph.nodes.keys())
            for i, node1_id in enumerate(node_list):
                for node2_id in node_list[i+1:]:
                    dx = positions[node2_id]['x'] - positions[node1_id]['x']
                    dy = positions[node2_id]['y'] - positions[node1_id]['y']
                    distance = math.sqrt(dx*dx + dy*dy) + 1e-6  # 避免除零
                    
                    # 排斥力
                    force = self._repulsion_strength / (distance * distance)
                    forces[node1_id]['x'] -= force * dx / distance
                    forces[node1_id]['y'] -= force * dy / distance
                    forces[node2_id]['x'] += force * dx / distance
                    forces[node2_id]['y'] += force * dy / distance
            
            # 计算吸引力（连接的节点对）
            for edge in graph.edges.values():
                source_pos = positions[edge.source_id]
                target_pos = positions[edge.target_id]
                
                dx = target_pos['x'] - source_pos['x']
                dy = target_pos['y'] - source_pos['y']
                distance = math.sqrt(dx*dx + dy*dy) + 1e-6
                
                # 吸引力
                force = self._attraction_strength * distance
                forces[edge.source_id]['x'] += force * dx / distance
                forces[edge.source_id]['y'] += force * dy / distance
                forces[edge.target_id]['x'] -= force * dx / distance
                forces[edge.target_id]['y'] -= force * dy / distance
            
            # 更新速度和位置
            for node_id in graph.nodes.keys():
                velocities[node_id]['x'] = (velocities[node_id]['x'] + forces[node_id]['x']) * self._damping
                velocities[node_id]['y'] = (velocities[node_id]['y'] + forces[node_id]['y']) * self._damping
                
                positions[node_id]['x'] += velocities[node_id]['x']
                positions[node_id]['y'] += velocities[node_id]['y']
        
        # 转换为 NodePosition
        result = {}
        for node_id, pos in positions.items():
            width, height = node_sizes.get(node_id, (120, 60))
            result[node_id] = NodePosition(
                node_id=node_id,
                x=pos['x'],
                y=pos['y'],
                width=width,
                height=height,
            )
        
        return result


class OrthogonalLayout(LayoutAlgorithm):
    """正交布局（网格布局）"""
    
    def __init__(self, grid_size: float = 150.0):
        """
        初始化正交布局
        
        Args:
            grid_size: 网格大小
        """
        self._grid_size = grid_size
    
    def layout(self, graph: NetworkGraph, node_sizes: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, NodePosition]:
        """计算正交布局"""
        if node_sizes is None:
            node_sizes = {}
        
        # 计算层级
        graph.calculate_levels()
        
        # 按层级分组
        levels: Dict[int, List[NetworkNode]] = {}
        for node in graph.nodes.values():
            level = node.level
            if level not in levels:
                levels[level] = []
            levels[level].append(node)
        
        positions = {}
        
        for level in sorted(levels.keys()):
            nodes = levels[level]
            y = level * self._grid_size
            
            for i, node in enumerate(nodes):
                width, height = node_sizes.get(node.node_id, (120, 60))
                x = i * self._grid_size
                
                positions[node.node_id] = NodePosition(
                    node_id=node.node_id,
                    x=x,
                    y=y,
                    width=width,
                    height=height,
                )
        
        return positions


class CompactLayout(LayoutAlgorithm):
    """紧凑布局（最小化空间）"""
    
    def __init__(self, min_spacing: float = 20.0):
        """
        初始化紧凑布局
        
        Args:
            min_spacing: 最小间距
        """
        self._min_spacing = min_spacing
    
    def layout(self, graph: NetworkGraph, node_sizes: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, NodePosition]:
        """计算紧凑布局"""
        # 使用层级布局作为基础
        hierarchical = HierarchicalLayout(
            level_spacing=100.0,
            node_spacing=self._min_spacing,
            horizontal_center=False
        )
        
        positions = hierarchical.layout(graph, node_sizes)
        
        # 进一步优化（移除空白空间）
        # TODO: 实现更紧凑的布局算法
        
        return positions

