"""层组件"""
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from ..network_graph import NetworkNode, NodeType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ComponentStyle(Enum):
    """组件样式"""
    BOX = "box"           # 矩形框
    ROUNDED = "rounded"   # 圆角矩形
    CIRCLE = "circle"     # 圆形
    DIAMOND = "diamond"   # 菱形
    HEXAGON = "hexagon"   # 六边形


@dataclass
class ComponentVisual:
    """组件视觉属性"""
    style: ComponentStyle = ComponentStyle.BOX
    width: float = 120.0
    height: float = 60.0
    color: str = "#4A90E2"
    border_color: str = "#2E5C8A"
    border_width: float = 2.0
    text_color: str = "#FFFFFF"
    font_size: float = 12.0


@dataclass
class LayerComponent:
    """层组件"""
    node: NetworkNode
    visual: ComponentVisual
    icon_path: Optional[str] = None
    
    def get_display_text(self) -> str:
        """获取显示文本"""
        return self.node.get_display_name()
    
    def get_info_text(self) -> str:
        """获取信息文本"""
        info_parts = []
        
        # 添加参数信息
        if self.node.node_type in [NodeType.CONV_1D, NodeType.CONV_2D, NodeType.CONV_3D]:
            if "out_channels" in self.node.parameters:
                info_parts.append(f"out={self.node.parameters['out_channels']}")
            if "kernel_size" in self.node.parameters:
                k = self.node.parameters['kernel_size']
                if isinstance(k, (list, tuple)):
                    k = k[0] if len(k) > 0 else k
                info_parts.append(f"k={k}")
        
        # 添加尺寸信息
        if self.node.output_shape:
            shape_str = "×".join(str(s) for s in self.node.output_shape[-3:])
            info_parts.append(f"({shape_str})")
        
        return " ".join(info_parts) if info_parts else ""


def get_component_for_node(node: NetworkNode, style: ComponentStyle = ComponentStyle.BOX) -> LayerComponent:
    """
    为节点创建组件
    
    Args:
        node: 网络节点
        style: 组件样式
        
    Returns:
        层组件
    """
    # 根据节点类型设置颜色
    color_map = {
        NodeType.CONV_1D: "#4A90E2",
        NodeType.CONV_2D: "#4A90E2",
        NodeType.CONV_3D: "#4A90E2",
        NodeType.LINEAR: "#50C878",
        NodeType.MAX_POOL: "#FF6B6B",
        NodeType.AVG_POOL: "#FF6B6B",
        NodeType.BATCH_NORM: "#FFA500",
        NodeType.RELU: "#9B59B6",
        NodeType.SIGMOID: "#9B59B6",
        NodeType.TANH: "#9B59B6",
        NodeType.DROPOUT: "#95A5A6",
        NodeType.TRANSFORMER_BLOCK: "#E74C3C",
        NodeType.ATTENTION: "#E74C3C",
        NodeType.RES_BLOCK: "#3498DB",
    }
    
    color = color_map.get(node.node_type, "#95A5A6")
    
    visual = ComponentVisual(
        style=style,
        color=color,
        border_color=_darken_color(color),
    )
    
    return LayerComponent(node=node, visual=visual)


def _darken_color(color: str) -> str:
        """加深颜色"""
        # 简单的颜色加深（实际实现可以使用更复杂的算法）
        if color.startswith('#'):
            # 提取 RGB
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            # 加深 30%
            r = int(r * 0.7)
            g = int(g * 0.7)
            b = int(b * 0.7)
            return f"#{r:02x}{g:02x}{b:02x}"
        return color


class ComponentFactory:
    """组件工厂"""
    
    @staticmethod
    def create_component(node: NetworkNode, style: ComponentStyle = ComponentStyle.BOX) -> LayerComponent:
        """
        创建组件
        
        Args:
            node: 网络节点
            style: 组件样式
            
        Returns:
            层组件
        """
        return get_component_for_node(node, style)
    
    @staticmethod
    def get_default_size(node_type: NodeType) -> Tuple[float, float]:
        """
        获取默认尺寸
        
        Args:
            node_type: 节点类型
            
        Returns:
            (宽度, 高度)
        """
        # 根据节点类型返回合适的尺寸
        size_map = {
            NodeType.CONV_2D: (140, 70),
            NodeType.LINEAR: (120, 60),
            NodeType.MAX_POOL: (100, 50),
            NodeType.BATCH_NORM: (100, 50),
            NodeType.RELU: (80, 40),
            NodeType.TRANSFORMER_BLOCK: (180, 100),
        }
        
        return size_map.get(node_type, (120, 60))

