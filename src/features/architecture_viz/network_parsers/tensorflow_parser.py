"""TensorFlow/Keras 模型解析器"""
from typing import Optional, Any
from pathlib import Path

from .base_parser import BaseParser
from ..network_graph import NetworkGraph, NetworkNode, NetworkEdge, NodeType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TensorFlowParser(BaseParser):
    """TensorFlow/Keras 模型解析器"""
    
    def can_parse(self, source: Any) -> bool:
        """检查是否可以解析"""
        try:
            import tensorflow as tf
            return isinstance(source, (tf.keras.Model, tf.Module))
        except ImportError:
            try:
                import keras
                return isinstance(source, keras.Model)
            except ImportError:
                return False
    
    def parse(self, source: Any) -> Optional[NetworkGraph]:
        """
        解析 TensorFlow/Keras 模型
        
        Args:
            source: Keras Model 实例或模型文件路径
            
        Returns:
            网络图对象
        """
        try:
            # 尝试导入 TensorFlow
            try:
                import tensorflow as tf
                tf_available = True
            except ImportError:
                try:
                    import keras
                    tf_available = False
                except ImportError:
                    logger.error("TensorFlow 或 Keras 未安装")
                    return None
            
            # 如果是路径，加载模型
            if isinstance(source, (str, Path)):
                if tf_available:
                    model = tf.keras.models.load_model(str(source))
                else:
                    import keras
                    model = keras.models.load_model(str(source))
            else:
                model = source
            
            graph = NetworkGraph(name=model.name if hasattr(model, 'name') else "Model")
            
            # 遍历模型层
            self._parse_layers(model, graph)
            
            # 计算层级
            graph.calculate_levels()
            
            logger.info(f"TensorFlow 模型解析成功: {graph.name}")
            return graph
            
        except Exception as e:
            logger.error(f"解析 TensorFlow 模型失败: {e}")
            return None
    
    def _parse_layers(self, model: Any, graph: NetworkGraph) -> None:
        """解析层"""
        # 获取模型配置
        if hasattr(model, 'get_config'):
            config = model.get_config()
            layers = config.get('layers', [])
        elif hasattr(model, 'layers'):
            layers = model.layers
        else:
            return
        
        # 创建节点映射
        node_map = {}
        
        for layer in layers:
            layer_name = layer.name if hasattr(layer, 'name') else str(layer)
            
            node = NetworkNode(
                name=layer_name,
                node_type=self._map_tensorflow_type(layer),
                parameters=self._extract_parameters(layer),
            )
            
            node_id = graph.add_node(node)
            node_map[layer_name] = node_id
        
        # 创建连接
        for layer in layers:
            layer_name = layer.name if hasattr(layer, 'name') else str(layer)
            if layer_name not in node_map:
                continue
            
            # 获取输入层
            if hasattr(layer, 'inbound_nodes'):
                for inbound_node in layer.inbound_nodes:
                    for inbound_layer in inbound_node.inbound_layers:
                        inbound_name = inbound_layer.name if hasattr(inbound_layer, 'name') else str(inbound_layer)
                        if inbound_name in node_map:
                            edge = NetworkEdge(
                                source_id=node_map[inbound_name],
                                target_id=node_map[layer_name],
                            )
                            graph.add_edge(edge)
    
    def _map_tensorflow_type(self, layer: Any) -> NodeType:
        """映射 TensorFlow 类型到 NodeType"""
        layer_type = type(layer).__name__
        
        type_map = {
            'Conv1D': NodeType.CONV_1D,
            'Conv2D': NodeType.CONV_2D,
            'Conv3D': NodeType.CONV_3D,
            'DepthwiseConv2D': NodeType.DEPTHWISE_CONV,
            'Conv2DTranspose': NodeType.TRANSPOSE_CONV,
            'Dense': NodeType.LINEAR,
            'MaxPooling2D': NodeType.MAX_POOL,
            'AveragePooling2D': NodeType.AVG_POOL,
            'GlobalAveragePooling2D': NodeType.GLOBAL_POOL,
            'BatchNormalization': NodeType.BATCH_NORM,
            'LayerNormalization': NodeType.LAYER_NORM,
            'GroupNormalization': NodeType.GROUP_NORM,
            'ReLU': NodeType.RELU,
            'Sigmoid': NodeType.SIGMOID,
            'Tanh': NodeType.TANH,
            'GELU': NodeType.GELU,
            'LeakyReLU': NodeType.LEAKY_RELU,
            'Dropout': NodeType.DROPOUT,
            'Flatten': NodeType.FLATTEN,
            'Reshape': NodeType.RESHAPE,
            'Concatenate': NodeType.CONCAT,
            'Add': NodeType.ADD,
            'Multiply': NodeType.MULTIPLY,
        }
        
        return type_map.get(layer_type, NodeType.CUSTOM)
    
    def _extract_parameters(self, layer: Any) -> Dict[str, Any]:
        """提取层参数"""
        params = {}
        
        if hasattr(layer, 'get_config'):
            config = layer.get_config()
            params.update(config)
        
        return params

