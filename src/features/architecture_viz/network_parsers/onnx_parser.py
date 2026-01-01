"""ONNX 模型解析器"""
from typing import Optional, Any
from pathlib import Path

from .base_parser import BaseParser
from ..network_graph import NetworkGraph, NetworkNode, NetworkEdge, NodeType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ONNXParser(BaseParser):
    """ONNX 模型解析器"""
    
    def can_parse(self, source: Any) -> bool:
        """检查是否可以解析"""
        if isinstance(source, (str, Path)):
            return Path(source).suffix.lower() == '.onnx'
        return False
    
    def parse(self, source: Any) -> Optional[NetworkGraph]:
        """
        解析 ONNX 模型
        
        Args:
            source: ONNX 模型文件路径
            
        Returns:
            网络图对象
        """
        try:
            import onnx
            
            # 加载 ONNX 模型
            if isinstance(source, (str, Path)):
                model = onnx.load(str(source))
            else:
                model = source
            
            graph = NetworkGraph(name=model.graph.name or "ONNX_Model")
            
            # 解析节点
            node_map = {}
            
            # 输入节点
            for input_tensor in model.graph.input:
                node = NetworkNode(
                    name=input_tensor.name,
                    node_type=NodeType.CUSTOM,
                )
                node_id = graph.add_node(node)
                node_map[input_tensor.name] = node_id
                graph.input_nodes.append(node_id)
            
            # 处理节点
            for onnx_node in model.graph.node:
                node = NetworkNode(
                    name=onnx_node.name,
                    node_type=self._map_onnx_type(onnx_node.op_type),
                    parameters=self._extract_attributes(onnx_node),
                )
                node_id = graph.add_node(node)
                node_map[onnx_node.name] = node_id
                
                # 创建连接
                for input_name in onnx_node.input:
                    if input_name in node_map:
                        edge = NetworkEdge(
                            source_id=node_map[input_name],
                            target_id=node_id,
                        )
                        graph.add_edge(edge)
                
                # 更新节点映射（输出）
                for output_name in onnx_node.output:
                    node_map[output_name] = node_id
            
            # 输出节点
            for output_tensor in model.graph.output:
                if output_tensor.name in node_map:
                    graph.output_nodes.append(node_map[output_tensor.name])
            
            # 计算层级
            graph.calculate_levels()
            
            logger.info(f"ONNX 模型解析成功: {graph.name}")
            return graph
            
        except ImportError:
            logger.error("ONNX 库未安装，请安装: pip install onnx")
            return None
        except Exception as e:
            logger.error(f"解析 ONNX 模型失败: {e}")
            return None
    
    def _map_onnx_type(self, op_type: str) -> NodeType:
        """映射 ONNX 操作类型到 NodeType"""
        type_map = {
            'Conv': NodeType.CONV_2D,
            'ConvTranspose': NodeType.TRANSPOSE_CONV,
            'Gemm': NodeType.LINEAR,
            'MatMul': NodeType.LINEAR,
            'MaxPool': NodeType.MAX_POOL,
            'AveragePool': NodeType.AVG_POOL,
            'GlobalAveragePool': NodeType.GLOBAL_POOL,
            'BatchNormalization': NodeType.BATCH_NORM,
            'LayerNormalization': NodeType.LAYER_NORM,
            'Relu': NodeType.RELU,
            'Sigmoid': NodeType.SIGMOID,
            'Tanh': NodeType.TANH,
            'Gelu': NodeType.GELU,
            'Dropout': NodeType.DROPOUT,
            'Flatten': NodeType.FLATTEN,
            'Reshape': NodeType.RESHAPE,
            'Concat': NodeType.CONCAT,
            'Add': NodeType.ADD,
            'Mul': NodeType.MULTIPLY,
        }
        
        return type_map.get(op_type, NodeType.CUSTOM)
    
    def _extract_attributes(self, onnx_node: Any) -> Dict[str, Any]:
        """提取 ONNX 节点属性"""
        params = {}
        
        for attr in onnx_node.attribute:
            attr_name = attr.name
            attr_value = None
            
            if attr.type == 1:  # FLOAT
                attr_value = attr.f
            elif attr.type == 2:  # INT
                attr_value = attr.i
            elif attr.type == 3:  # STRING
                attr_value = attr.s.decode('utf-8')
            elif attr.type == 6:  # INTS
                attr_value = list(attr.ints)
            elif attr.type == 7:  # FLOATS
                attr_value = list(attr.floats)
            
            if attr_value is not None:
                params[attr_name] = attr_value
        
        return params

