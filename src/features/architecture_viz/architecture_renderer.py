"""
架构渲染器
Architecture Renderer

渲染网络架构图
"""

from typing import Dict, Optional, Any, Tuple
from pathlib import Path
import math
from PyQt6.QtGui import QPainter, QPixmap, QColor, QFont, QPen
from PyQt6.QtCore import Qt, QRectF, QPointF

from .network_graph import NetworkGraph, NetworkNode
from .layout_algorithms import LayoutAlgorithm, HierarchicalLayout, NodePosition
from .components import get_component_for_node

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ArchitectureRenderer:
    """架构渲染器"""
    
    def __init__(self, layout_algorithm: Optional[LayoutAlgorithm] = None):
        """
        初始化架构渲染器
        
        Args:
            layout_algorithm: 布局算法（None 表示使用默认）
        """
        self._layout_algorithm = layout_algorithm or HierarchicalLayout()
        self._show_params: bool = True
        self._show_flops: bool = False
        self._show_shapes: bool = True
    
    def render_to_image(
        self,
        graph: NetworkGraph,
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300
    ) -> QPixmap:
        """
        渲染为图像
        
        Args:
            graph: 网络图
            width: 图像宽度
            height: 图像高度
            dpi: DPI
            
        Returns:
            QPixmap 图像
        """
        # 计算布局
        node_sizes = self._calculate_node_sizes(graph)
        positions = self._layout_algorithm.layout(graph, node_sizes)
        
        # 创建图像
        pixmap = QPixmap(width, height)
        pixmap.fill(QColor(255, 255, 255))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 绘制网络图
        self._draw_graph(painter, graph, positions, width, height)
        
        painter.end()
        
        return pixmap
    
    def _calculate_node_sizes(self, graph: NetworkGraph) -> Dict[str, Tuple[float, float]]:
        """计算节点尺寸"""
        sizes = {}
        
        for node in graph.nodes.values():
            # 根据节点类型和内容计算尺寸
            component = get_component_for_node(node)
            visual = component.visual
            sizes[node.node_id] = (visual.width, visual.height)
        
        return sizes
    
    def _draw_graph(
        self,
        painter: QPainter,
        graph: NetworkGraph,
        positions: Dict[str, NodePosition],
        canvas_width: int,
        canvas_height: int
    ) -> None:
        """绘制网络图"""
        if not positions:
            return
        
        # 计算边界
        min_x = min(pos.x for pos in positions.values())
        max_x = max(pos.x + pos.width for pos in positions.values())
        min_y = min(pos.y for pos in positions.values())
        max_y = max(pos.y + pos.height for pos in positions.values())
        
        graph_width = max_x - min_x
        graph_height = max_y - min_y
        
        # 计算缩放和偏移（居中）
        scale_x = (canvas_width - 40) / graph_width if graph_width > 0 else 1
        scale_y = (canvas_height - 40) / graph_height if graph_height > 0 else 1
        scale = min(scale_x, scale_y, 1.0)  # 不放大
        
        offset_x = (canvas_width - graph_width * scale) / 2 - min_x * scale
        offset_y = (canvas_height - graph_height * scale) / 2 - min_y * scale
        
        # 绘制边
        for edge in graph.edges.values():
            source_pos = positions.get(edge.source_id)
            target_pos = positions.get(edge.target_id)
            
            if source_pos and target_pos:
                self._draw_edge(
                    painter,
                    source_pos, target_pos,
                    offset_x, offset_y, scale
                )
        
        # 绘制节点
        for node in graph.nodes.values():
            pos = positions.get(node.node_id)
            if pos:
                self._draw_node(
                    painter,
                    node, pos,
                    offset_x, offset_y, scale
                )
    
    def _draw_node(
        self,
        painter: QPainter,
        node: NetworkNode,
        position: NodePosition,
        offset_x: float,
        offset_y: float,
        scale: float
    ) -> None:
        """绘制节点"""
        component = get_component_for_node(node)
        visual = component.visual
        
        x = position.x * scale + offset_x
        y = position.y * scale + offset_y
        width = position.width * scale
        height = position.height * scale
        
        # 绘制节点形状
        rect = QRectF(x, y, width, height)
        
        # 填充
        painter.setBrush(QColor(visual.color))
        painter.setPen(QPen(QColor(visual.border_color), visual.border_width))
        
        if visual.style.value == "rounded":
            painter.drawRoundedRect(rect, 5, 5)
        else:
            painter.drawRect(rect)
        
        # 绘制文本
        painter.setPen(QColor(visual.text_color))
        font = QFont("Arial", int(visual.font_size * scale))
        painter.setFont(font)
        
        text = component.get_display_text()
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
        
        # 绘制信息文本
        if self._show_shapes:
            info_text = component.get_info_text()
            if info_text:
                info_rect = QRectF(x, y + height * 0.6, width, height * 0.4)
                small_font = QFont("Arial", int(visual.font_size * 0.7 * scale))
                painter.setFont(small_font)
                painter.drawText(info_rect, Qt.AlignmentFlag.AlignCenter, info_text)
    
    def _draw_edge(
        self,
        painter: QPainter,
        source_pos: NodePosition,
        target_pos: NodePosition,
        offset_x: float,
        offset_y: float,
        scale: float
    ) -> None:
        """绘制边"""
        # 计算连接点
        source_x = (source_pos.x + source_pos.width / 2) * scale + offset_x
        source_y = (source_pos.y + source_pos.height) * scale + offset_y
        target_x = (target_pos.x + target_pos.width / 2) * scale + offset_x
        target_y = target_pos.y * scale + offset_y
        
        # 绘制箭头线
        pen = QPen(QColor(100, 100, 100), 2)
        painter.setPen(pen)
        painter.drawLine(
            QPointF(source_x, source_y),
            QPointF(target_x, target_y)
        )
        
        # 绘制箭头
        self._draw_arrow(painter, source_x, source_y, target_x, target_y)
    
    def _draw_arrow(
        self,
        painter: QPainter,
        x1: float, y1: float,
        x2: float, y2: float
    ) -> None:
        """绘制箭头"""
        # 计算箭头角度
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_length = 10
        arrow_angle = math.pi / 6
        
        # 箭头点
        arrow_x1 = x2 - arrow_length * math.cos(angle - arrow_angle)
        arrow_y1 = y2 - arrow_length * math.sin(angle - arrow_angle)
        arrow_x2 = x2 - arrow_length * math.cos(angle + arrow_angle)
        arrow_y2 = y2 - arrow_length * math.sin(angle + arrow_angle)
        
        painter.drawLine(QPointF(x2, y2), QPointF(arrow_x1, arrow_y1))
        painter.drawLine(QPointF(x2, y2), QPointF(arrow_x2, arrow_y2))
    
    def set_show_params(self, show: bool) -> None:
        """设置是否显示参数"""
        self._show_params = show
    
    def set_show_flops(self, show: bool) -> None:
        """设置是否显示计算量"""
        self._show_flops = show
    
    def set_show_shapes(self, show: bool) -> None:
        """设置是否显示尺寸"""
        self._show_shapes = show

