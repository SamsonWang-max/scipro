"""
流水线编辑器 UI
Pipeline Editor Widget

可视化 DAG 编辑器
"""

from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGraphicsView,
    QGraphicsScene, QPushButton, QToolBar, QComboBox,
    QLabel, QSplitter, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, pyqtSignal, QPointF
from PyQt6.QtGui import QColor, QPen, QBrush

from ..pipeline_model import Pipeline, PipelineNode, PipelineEdge, NodeType
from ..pipeline_executor import PipelineExecutor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PipelineEditorWidget(QWidget):
    """流水线编辑器"""
    
    # 信号
    pipeline_changed = pyqtSignal(Pipeline)
    
    def __init__(self, pipeline: Optional[Pipeline] = None, parent=None):
        """
        初始化流水线编辑器
        
        Args:
            pipeline: 流水线对象
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._pipeline = pipeline or Pipeline()
        self._selected_nodes: List[str] = []
        self._dragging = False
        
        self._init_ui()
        self._refresh_view()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 工具栏
        toolbar = QToolBar(self)
        
        # 节点类型选择
        toolbar.addWidget(QLabel("添加节点:", self))
        self._node_type_combo = QComboBox(self)
        self._node_type_combo.addItems([nt.value for nt in NodeType])
        toolbar.addWidget(self._node_type_combo)
        
        add_btn = QPushButton("添加", self)
        add_btn.clicked.connect(self._on_add_node)
        toolbar.addWidget(add_btn)
        
        toolbar.addSeparator()
        
        # 执行按钮
        execute_btn = QPushButton("执行", self)
        execute_btn.clicked.connect(self._on_execute)
        toolbar.addWidget(execute_btn)
        
        layout.addWidget(toolbar)
        
        # 主分割器
        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        
        # 左侧：节点列表
        node_list = QListWidget(self)
        node_list.setMaximumWidth(200)
        for node_type in NodeType:
            item = QListWidgetItem(node_type.value)
            item.setData(Qt.ItemDataRole.UserRole, node_type)
            node_list.addItem(item)
        splitter.addWidget(node_list)
        
        # 中间：图形视图
        self._scene = QGraphicsScene(self)
        self._view = QGraphicsView(self._scene)
        self._view.setRenderHint(self._view.RenderHint.Antialiasing)
        self._view.setDragMode(self._view.DragMode.RubberBandDrag)
        splitter.addWidget(self._view)
        
        splitter.setSizes([200, 800])
        layout.addWidget(splitter)
    
    def _refresh_view(self) -> None:
        """刷新视图"""
        self._scene.clear()
        
        # 绘制节点
        for node in self._pipeline.nodes.values():
            self._draw_node(node)
        
        # 绘制边
        for edge in self._pipeline.edges.values():
            self._draw_edge(edge)
    
    def _draw_node(self, node: PipelineNode) -> None:
        """绘制节点"""
        from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsTextItem
        
        # 创建矩形项
        rect_item = QGraphicsRectItem(
            node.position_x, node.position_y,
            120, 60
        )
        
        # 设置样式
        rect_item.setBrush(QBrush(QColor(100, 150, 255)))
        rect_item.setPen(QPen(QColor(50, 100, 200), 2))
        
        # 存储节点 ID
        rect_item.setData(0, node.node_id)
        
        self._scene.addItem(rect_item)
        
        # 添加文本
        text_item = QGraphicsTextItem(node.get_display_name())
        text_item.setPos(node.position_x + 10, node.position_y + 20)
        text_item.setParentItem(rect_item)
    
    def _draw_edge(self, edge: PipelineEdge) -> None:
        """绘制边"""
        from PyQt6.QtWidgets import QGraphicsLineItem
        
        source_node = self._pipeline.nodes.get(edge.source_id)
        target_node = self._pipeline.nodes.get(edge.target_id)
        
        if not source_node or not target_node:
            return
        
        # 计算连接点
        source_x = source_node.position_x + 120
        source_y = source_node.position_y + 30
        target_x = target_node.position_x
        target_y = target_node.position_y + 30
        
        # 创建线项
        line_item = QGraphicsLineItem(source_x, source_y, target_x, target_y)
        line_item.setPen(QPen(QColor(100, 100, 100), 2))
        
        self._scene.addItem(line_item)
    
    def _on_add_node(self) -> None:
        """添加节点"""
        node_type_str = self._node_type_combo.currentText()
        node_type = NodeType(node_type_str)
        
        node = PipelineNode(
            name=f"{node_type_str}_{len(self._pipeline.nodes)}",
            node_type=node_type,
            position_x=100 + len(self._pipeline.nodes) * 150,
            position_y=100,
        )
        
        self._pipeline.add_node(node)
        self._refresh_view()
        self.pipeline_changed.emit(self._pipeline)
    
    def _on_execute(self) -> None:
        """执行流水线"""
        executor = PipelineExecutor(self._pipeline)
        # 在后台线程执行
        executor.execute()
    
    def get_pipeline(self) -> Pipeline:
        """获取流水线"""
        return self._pipeline
    
    def set_pipeline(self, pipeline: Pipeline) -> None:
        """设置流水线"""
        self._pipeline = pipeline
        self._refresh_view()

