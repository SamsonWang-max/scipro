"""
架构编辑器
Architecture Editor

交互式网络架构编辑
"""

from typing import Optional, List, Dict, Any, Tuple
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGraphicsView,
    QGraphicsScene, QPushButton, QToolBar, QComboBox,
    QLabel, QLineEdit, QDialog, QFormLayout, QSpinBox,
    QDoubleSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QPointF
from PyQt6.QtGui import QColor, QPen, QBrush

from .network_graph import NetworkGraph, NetworkNode, NetworkEdge, NodeType
from .layout_algorithms import HierarchicalLayout, NodePosition
from .components import get_component_for_node

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ArchitectureEditor(QWidget):
    """架构编辑器"""
    
    # 信号
    graph_changed = pyqtSignal(NetworkGraph)
    
    def __init__(self, graph: Optional[NetworkGraph] = None, parent=None):
        """
        初始化架构编辑器
        
        Args:
            graph: 网络图
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._graph = graph or NetworkGraph()
        self._selected_nodes: List[str] = []
        self._dragging = False
        self._drag_start_pos: Optional[QPointF] = None
        
        self._init_ui()
        self._refresh_view()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 工具栏
        toolbar = QToolBar(self)
        
        # 添加组件按钮
        add_conv_btn = QPushButton("添加卷积层", self)
        add_conv_btn.clicked.connect(lambda: self._add_layer(NodeType.CONV_2D))
        toolbar.addWidget(add_conv_btn)
        
        add_fc_btn = QPushButton("添加全连接层", self)
        add_fc_btn.clicked.connect(lambda: self._add_layer(NodeType.LINEAR))
        toolbar.addWidget(add_fc_btn)
        
        add_pool_btn = QPushButton("添加池化层", self)
        add_pool_btn.clicked.connect(lambda: self._add_layer(NodeType.MAX_POOL))
        toolbar.addWidget(add_pool_btn)
        
        toolbar.addSeparator()
        
        # 布局按钮
        layout_btn = QPushButton("自动布局", self)
        layout_btn.clicked.connect(self._auto_layout)
        toolbar.addWidget(layout_btn)
        
        layout.addWidget(toolbar)
        
        # 图形视图
        self._scene = QGraphicsScene(self)
        self._view = QGraphicsView(self._scene)
        self._view.setRenderHint(self._view.RenderHint.Antialiasing)
        self._view.setDragMode(self._view.DragMode.RubberBandDrag)
        layout.addWidget(self._view)
    
    def _refresh_view(self) -> None:
        """刷新视图"""
        self._scene.clear()
        
        # 计算布局
        layout_algorithm = HierarchicalLayout()
        node_sizes = self._calculate_node_sizes()
        positions = layout_algorithm.layout(self._graph, node_sizes)
        
        # 绘制边
        for edge in self._graph.edges.values():
            self._draw_edge(edge, positions)
        
        # 绘制节点
        for node in self._graph.nodes.values():
            pos = positions.get(node.node_id)
            if pos:
                self._draw_node(node, pos)
    
    def _calculate_node_sizes(self) -> Dict[str, Tuple[float, float]]:
        """计算节点尺寸"""
        sizes = {}
        for node in self._graph.nodes.values():
            component = get_component_for_node(node)
            visual = component.visual
            sizes[node.node_id] = (visual.width, visual.height)
        return sizes
    
    def _draw_node(self, node: NetworkNode, position: NodePosition) -> None:
        """绘制节点"""
        from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsTextItem
        
        component = get_component_for_node(node)
        visual = component.visual
        
        # 创建矩形项
        rect_item = QGraphicsRectItem(
            position.x, position.y,
            position.width, position.height
        )
        
        # 设置样式
        rect_item.setBrush(QBrush(QColor(visual.color)))
        rect_item.setPen(QPen(QColor(visual.border_color), visual.border_width))
        
        # 存储节点 ID
        rect_item.setData(0, node.node_id)
        
        self._scene.addItem(rect_item)
        
        # 添加文本
        text_item = QGraphicsTextItem(component.get_display_text())
        text_item.setPos(position.x, position.y)
        text_item.setDefaultTextColor(QColor(visual.text_color))
        text_item.setParentItem(rect_item)
    
    def _draw_edge(self, edge: NetworkEdge, positions: Dict[str, NodePosition]) -> None:
        """绘制边"""
        from PyQt6.QtWidgets import QGraphicsLineItem
        
        source_pos = positions.get(edge.source_id)
        target_pos = positions.get(edge.target_id)
        
        if not source_pos or not target_pos:
            return
        
        # 计算连接点
        source_x = source_pos.x + source_pos.width / 2
        source_y = source_pos.y + source_pos.height
        target_x = target_pos.x + target_pos.width / 2
        target_y = target_pos.y
        
        # 创建线项
        line_item = QGraphicsLineItem(source_x, source_y, target_x, target_y)
        line_item.setPen(QPen(QColor(100, 100, 100), 2))
        
        self._scene.addItem(line_item)
    
    def _add_layer(self, node_type: NodeType) -> None:
        """添加层"""
        node = NetworkNode(
            name=f"{node_type.value}_{len(self._graph.nodes)}",
            node_type=node_type,
        )
        
        self._graph.add_node(node)
        
        # 如果已有节点，创建连接
        if len(self._graph.nodes) > 1:
            # 连接到最后一个输出节点
            if self._graph.output_nodes:
                last_output = self._graph.output_nodes[-1]
            else:
                last_output = list(self._graph.nodes.keys())[-2]
            
            edge = NetworkEdge(
                source_id=last_output,
                target_id=node.node_id,
            )
            self._graph.add_edge(edge)
        
        # 更新输出节点
        if not self._graph.input_nodes:
            self._graph.input_nodes.append(node.node_id)
        self._graph.output_nodes = [node.node_id]
        
        self._refresh_view()
        self.graph_changed.emit(self._graph)
    
    def _auto_layout(self) -> None:
        """自动布局"""
        self._refresh_view()
    
    def get_graph(self) -> NetworkGraph:
        """获取网络图"""
        return self._graph
    
    def set_graph(self, graph: NetworkGraph) -> None:
        """设置网络图"""
        self._graph = graph
        self._refresh_view()

