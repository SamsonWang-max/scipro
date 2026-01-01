"""PyTorch 模型解析器"""
from typing import Optional, Any, Dict
from pathlib import Path

from .base_parser import BaseParser
from ..network_graph import NetworkGraph, NetworkNode, NetworkEdge, NodeType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PyTorchParser(BaseParser):
    """PyTorch 模型解析器"""
    
    def can_parse(self, source: Any) -> bool:
        """检查是否可以解析"""
        try:
            import torch
            return isinstance(source, torch.nn.Module)
        except ImportError:
            return False
    
    def parse(self, source: Any) -> Optional[NetworkGraph]:
        """
        解析 PyTorch 模型
        
        Args:
            source: torch.nn.Module 实例或模型文件路径
            
        Returns:
            网络图对象
        """
        try:
            import torch
            
            # 如果是路径，加载模型
            if isinstance(source, (str, Path)):
                model = torch.load(source, map_location='cpu')
            else:
                model = source
            
            if not isinstance(model, torch.nn.Module):
                logger.error("源对象不是 PyTorch 模型")
                return None
            
            graph = NetworkGraph(name=model.__class__.__name__)
            
            # 遍历模型结构
            self._parse_module(model, graph, parent_id=None, level=0)
            
            # 计算层级
            graph.calculate_levels()
            
            logger.info(f"PyTorch 模型解析成功: {graph.name}")
            return graph
            
        except Exception as e:
            logger.error(f"解析 PyTorch 模型失败: {e}")
            return None
    
    def _parse_module(
        self,
        module: Any,
        graph: NetworkGraph,
        parent_id: Optional[str],
        level: int
    ) -> Optional[str]:
        """
        解析模块
        
        Args:
            module: torch.nn.Module
            graph: 网络图
            parent_id: 父节点 ID
            level: 层级
            
        Returns:
            节点 ID
        """
        import torch
        
        # 创建节点
        node = NetworkNode(
            name=module.__class__.__name__,
            node_type=self._map_pytorch_type(module),
            parameters=self._extract_parameters(module),
            level=level,
            parent_id=parent_id,
        )
        
        # 计算参数量
        node.param_count = sum(p.numel() for p in module.parameters())
        
        node_id = graph.add_node(node)
        
        # 如果是容器模块，递归解析子模块
        if len(list(module.children())) > 0:
            for child_name, child_module in module.named_children():
                child_id = self._parse_module(child_module, graph, node_id, level + 1)
                if child_id:
                    # 创建边
                    edge = NetworkEdge(
                        source_id=node_id,
                        target_id=child_id,
                    )
                    graph.add_edge(edge)
        
        return node_id
    
    def _map_pytorch_type(self, module: Any) -> NodeType:
        """映射 PyTorch 类型到 NodeType"""
        import torch.nn as nn
        
        type_map = {
            nn.Conv1d: NodeType.CONV_1D,
            nn.Conv2d: NodeType.CONV_2D,
            nn.Conv3d: NodeType.CONV_3D,
            nn.ConvTranspose2d: NodeType.TRANSPOSE_CONV,
            nn.Linear: NodeType.LINEAR,
            nn.MaxPool2d: NodeType.MAX_POOL,
            nn.AvgPool2d: NodeType.AVG_POOL,
            nn.AdaptiveAvgPool2d: NodeType.ADAPTIVE_POOL,
            nn.BatchNorm2d: NodeType.BATCH_NORM,
            nn.LayerNorm: NodeType.LAYER_NORM,
            nn.GroupNorm: NodeType.GROUP_NORM,
            nn.InstanceNorm2d: NodeType.INSTANCE_NORM,
            nn.ReLU: NodeType.RELU,
            nn.Sigmoid: NodeType.SIGMOID,
            nn.Tanh: NodeType.TANH,
            nn.GELU: NodeType.GELU,
            nn.LeakyReLU: NodeType.LEAKY_RELU,
            nn.Dropout: NodeType.DROPOUT,
            nn.Flatten: NodeType.FLATTEN,
        }
        
        module_type = type(module)
        return type_map.get(module_type, NodeType.CUSTOM)
    
    def _extract_parameters(self, module: Any) -> Dict[str, Any]:
        """提取模块参数"""
        params = {}
        
        # 提取常见参数
        if hasattr(module, 'out_channels'):
            params['out_channels'] = module.out_channels
        if hasattr(module, 'in_channels'):
            params['in_channels'] = module.in_channels
        if hasattr(module, 'kernel_size'):
            params['kernel_size'] = module.kernel_size
        if hasattr(module, 'stride'):
            params['stride'] = module.stride
        if hasattr(module, 'padding'):
            params['padding'] = module.padding
        if hasattr(module, 'num_features'):
            params['num_features'] = module.num_features
        if hasattr(module, 'num_groups'):
            params['num_groups'] = module.num_groups
        if hasattr(module, 'p'):
            params['p'] = module.p  # Dropout probability
        
        return params

