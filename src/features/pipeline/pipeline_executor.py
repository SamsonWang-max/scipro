"""
流水线执行器
Pipeline Executor

执行流水线并管理执行状态
"""

from typing import Dict, List, Optional, Any, Callable
from collections import deque
from PyQt6.QtCore import QObject, pyqtSignal, QThread

from .pipeline_model import Pipeline, PipelineNode, PipelineEdge
from .nodes.base_node import BaseNode
from .nodes import (
    FileInputNode, DataInputNode, ConstantNode,
    ImageProcessNode, FilterNode, TransformNode, AggregateNode,
    ImageRenderNode, ChartRenderNode, LayoutNode,
    ExportNode, DisplayNode
)

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PipelineExecutor(QObject):
    """流水线执行器"""
    
    # 信号
    node_started = pyqtSignal(str)  # node_id
    node_finished = pyqtSignal(str, Any)  # node_id, result
    node_failed = pyqtSignal(str, str)  # node_id, error
    progress_updated = pyqtSignal(int, int)  # current, total
    execution_finished = pyqtSignal()
    execution_cancelled = pyqtSignal()
    
    def __init__(self, pipeline: Pipeline, parent=None):
        """
        初始化执行器
        
        Args:
            pipeline: 流水线对象
            parent: 父对象
        """
        super().__init__(parent)
        
        self._pipeline = pipeline
        self._node_factories: Dict[str, Callable] = self._register_node_factories()
        self._cache: Dict[str, Any] = {}  # 中间结果缓存
        self._cancelled = False
        self._paused = False
    
    def _register_node_factories(self) -> Dict[str, Callable]:
        """注册节点工厂"""
        from .pipeline_model import NodeType
        
        return {
            NodeType.FILE_INPUT.value: FileInputNode,
            NodeType.DATA_INPUT.value: DataInputNode,
            NodeType.CONSTANT.value: ConstantNode,
            NodeType.IMAGE_PROCESS.value: ImageProcessNode,
            NodeType.FILTER.value: FilterNode,
            NodeType.TRANSFORM.value: TransformNode,
            NodeType.AGGREGATE.value: AggregateNode,
            NodeType.IMAGE_RENDER.value: ImageRenderNode,
            NodeType.CHART_RENDER.value: ChartRenderNode,
            NodeType.LAYOUT.value: LayoutNode,
            NodeType.EXPORT.value: ExportNode,
            NodeType.DISPLAY.value: DisplayNode,
        }
    
    def execute(self, use_cache: bool = True) -> bool:
        """
        执行流水线
        
        Args:
            use_cache: 是否使用缓存
            
        Returns:
            是否成功
        """
        # 验证流水线
        is_valid, error = self._pipeline.validate()
        if not is_valid:
            logger.error(f"流水线验证失败: {error}")
            return False
        
        # 重置状态
        self._pipeline.reset_state()
        if not use_cache:
            self._cache.clear()
        
        self._cancelled = False
        self._paused = False
        
        try:
            # 拓扑排序
            execution_order = self._topological_sort()
            
            if not execution_order:
                logger.error("无法确定执行顺序（可能存在环）")
                return False
            
            total_nodes = len(execution_order)
            completed = 0
            
            # 执行节点
            for node_id in execution_order:
                if self._cancelled:
                    self.execution_cancelled.emit()
                    return False
                
                # 等待暂停恢复
                while self._paused and not self._cancelled:
                    import time
                    time.sleep(0.1)
                
                node = self._pipeline.nodes[node_id]
                
                # 检查缓存
                if use_cache and node_id in self._cache:
                    node._result = self._cache[node_id]
                    node._executed = True
                    completed += 1
                    self.progress_updated.emit(completed, total_nodes)
                    continue
                
                # 创建节点实例
                node_instance = self._create_node_instance(node)
                if not node_instance:
                    logger.error(f"无法创建节点实例: {node_id}")
                    continue
                
                # 获取输入数据
                inputs = self._get_node_inputs(node_id)
                
                # 执行节点
                self.node_started.emit(node_id)
                
                try:
                    outputs = node_instance.execute(inputs)
                    
                    # 保存结果
                    node._result = outputs
                    node._executed = True
                    
                    if use_cache:
                        self._cache[node_id] = outputs
                    
                    self.node_finished.emit(node_id, outputs)
                    
                except Exception as e:
                    error_msg = str(e)
                    node._error = error_msg
                    logger.error(f"节点执行失败 {node_id}: {error_msg}")
                    self.node_failed.emit(node_id, error_msg)
                    # 继续执行其他节点
                
                completed += 1
                self.progress_updated.emit(completed, total_nodes)
            
            self.execution_finished.emit()
            logger.info("流水线执行完成")
            return True
            
        except Exception as e:
            logger.error(f"流水线执行失败: {e}")
            return False
    
    def _topological_sort(self) -> List[str]:
        """
        拓扑排序
        
        Returns:
            节点 ID 列表（执行顺序）
        """
        # 计算每个节点的入度
        in_degree = {node_id: 0 for node_id in self._pipeline.nodes.keys()}
        for edge in self._pipeline.edges.values():
            in_degree[edge.target_id] += 1
        
        # 找到所有入度为 0 的节点
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
        result = []
        
        while queue:
            node_id = queue.popleft()
            result.append(node_id)
            
            # 减少相邻节点的入度
            for edge in self._pipeline.get_outgoing_edges(node_id):
                target_id = edge.target_id
                in_degree[target_id] -= 1
                if in_degree[target_id] == 0:
                    queue.append(target_id)
        
        # 检查是否有环
        if len(result) != len(self._pipeline.nodes):
            return []
        
        return result
    
    def _create_node_instance(self, node: PipelineNode) -> Optional[BaseNode]:
        """创建节点实例"""
        factory = self._node_factories.get(node.node_type.value)
        if factory:
            try:
                return factory(node)
            except Exception as e:
                logger.error(f"创建节点实例失败 {node.node_id}: {e}")
        return None
    
    def _get_node_inputs(self, node_id: str) -> Dict[int, Any]:
        """获取节点的输入数据"""
        inputs = {}
        
        for edge in self._pipeline.get_incoming_edges(node_id):
            source_node = self._pipeline.nodes[edge.source_id]
            if source_node._executed and source_node._result:
                # 从源节点的输出获取数据
                port_data = source_node._result.get(edge.source_port)
                inputs[edge.target_port] = port_data
        
        return inputs
    
    def cancel(self) -> None:
        """取消执行"""
        self._cancelled = True
        logger.info("流水线执行已取消")
    
    def pause(self) -> None:
        """暂停执行"""
        self._paused = True
        logger.info("流水线执行已暂停")
    
    def resume(self) -> None:
        """继续执行"""
        self._paused = False
        logger.info("流水线执行已继续")
    
    def clear_cache(self) -> None:
        """清空缓存"""
        self._cache.clear()
    
    def get_node_result(self, node_id: str) -> Optional[Any]:
        """获取节点结果"""
        node = self._pipeline.nodes.get(node_id)
        if node and node._executed:
            return node._result
        return None

