"""
架构图渲染器
Architecture Renderer

神经网络架构、数据流图等可视化渲染。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base_renderer import BaseRenderer, RenderOutput, RenderStyle, RenderTheme, RenderError


class ArchitectureRenderer(BaseRenderer):
    """
    架构图渲染器
    
    支持神经网络层、数据流图、模块化结构图等可视化。
    """
    
    def __init__(
        self,
        style: Optional[RenderStyle] = None,
        theme: Optional[RenderTheme] = None,
    ):
        """初始化架构图渲染器"""
        super().__init__(style, theme)
    
    def render(
        self,
        data: Dict[str, Any],
        layout: str = "auto",
        **kwargs
    ) -> RenderOutput:
        """
        渲染架构图
        
        Args:
            data: 架构数据
            layout: 布局方式 (auto, hierarchical, linear)
            **kwargs: 额外参数
            
        Returns:
            渲染输出
        """
        architecture_type = data.get("type", "neural_network")
        
        if architecture_type == "neural_network":
            return self._render_neural_network(data, layout, **kwargs)
        elif architecture_type == "dataflow":
            return self._render_dataflow(data, layout, **kwargs)
        elif architecture_type == "modular":
            return self._render_modular(data, layout, **kwargs)
        else:
            raise RenderError(f"未知的架构类型: {architecture_type}")
    
    def _render_neural_network(
        self,
        data: Dict[str, Any],
        layout: str,
        **kwargs
    ) -> RenderOutput:
        """渲染神经网络"""
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch
        import matplotlib.patches as mpatches
        
        fig, ax = self._create_figure()
        
        layers = data.get("layers", [])
        connections = data.get("connections", [])
        
        if layout == "auto":
            layout = "hierarchical" if len(layers) > 3 else "linear"
        
        # 计算布局
        if layout == "hierarchical":
            positions = self._layout_hierarchical(layers)
        else:
            positions = self._layout_linear(layers)
        
        # 绘制层
        for i, layer in enumerate(layers):
            pos = positions[i]
            name = layer.get("name", f"Layer {i}")
            layer_type = layer.get("type", "dense")
            units = layer.get("units", None)
            activation = layer.get("activation", None)
            
            # 绘制层节点
            color = self._get_layer_color(layer_type)
            
            # 文本
            text = name
            if units:
                text += f"\n({units})"
            if activation:
                text += f"\n{activation}"
            
            # 绘制矩形
            rect = FancyBboxPatch(
                (pos[0] - 0.8, pos[1] - 0.3),
                1.6, 0.6,
                boxstyle="round,pad=0.1",
                facecolor=color,
                edgecolor="black",
                linewidth=1.5,
                alpha=0.8
            )
            ax.add_patch(rect)
            
            # 文本
            ax.text(
                pos[0], pos[1],
                text,
                ha="center", va="center",
                fontsize=self._style.font_size - 2,
                color="black",
                weight="bold"
            )
        
        # 绘制连接
        for conn in connections:
            from_idx = conn.get("from")
            to_idx = conn.get("to")
            
            if from_idx < len(positions) and to_idx < len(positions):
                from_pos = positions[from_idx]
                to_pos = positions[to_idx]
                
                # 箭头
                arrow = FancyArrowPatch(
                    (from_pos[0] + 0.8, from_pos[1]),
                    (to_pos[0] - 0.8, to_pos[1]),
                    arrowstyle="->",
                    mutation_scale=20,
                    linewidth=1,
                    color="gray",
                    alpha=0.6
                )
                ax.add_patch(arrow)
        
        ax.set_xlim(-1, max(pos[0] for pos in positions) + 2)
        ax.set_ylim(min(pos[1] for pos in positions) - 1, max(pos[1] for pos in positions) + 1)
        ax.set_aspect("equal")
        ax.axis("off")
        
        title = data.get("title", "Neural Network Architecture")
        ax.set_title(title, color=self._style.fg_color, fontsize=self._style.font_size + 2, pad=20)
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_dataflow(
        self,
        data: Dict[str, Any],
        layout: str,
        **kwargs
    ) -> RenderOutput:
        """渲染数据流图"""
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
        import matplotlib.patches as mpatches
        
        fig, ax = self._create_figure()
        
        nodes = data.get("nodes", [])
        edges = data.get("edges", [])
        
        # 自动布局
        positions = self._layout_graph(nodes, edges)
        
        # 绘制节点
        for i, node in enumerate(nodes):
            pos = positions[i]
            name = node.get("name", f"Node {i}")
            node_type = node.get("type", "process")
            
            color = self._get_node_color(node_type)
            
            # 绘制节点（圆形或矩形）
            if node_type in ["input", "output"]:
                circle = Circle(pos, 0.4, facecolor=color, edgecolor="black", linewidth=2, alpha=0.8)
                ax.add_patch(circle)
                ax.text(pos[0], pos[1], name, ha="center", va="center", fontsize=self._style.font_size - 1, weight="bold")
            else:
                rect = Rectangle(
                    (pos[0] - 0.6, pos[1] - 0.3),
                    1.2, 0.6,
                    facecolor=color,
                    edgecolor="black",
                    linewidth=2,
                    alpha=0.8
                )
                ax.add_patch(rect)
                ax.text(pos[0], pos[1], name, ha="center", va="center", fontsize=self._style.font_size - 1, weight="bold")
        
        # 绘制边
        for edge in edges:
            from_idx = edge.get("from")
            to_idx = edge.get("to")
            label = edge.get("label", "")
            
            if from_idx < len(positions) and to_idx < len(positions):
                from_pos = positions[from_idx]
                to_pos = positions[to_idx]
                
                # 箭头
                dx = to_pos[0] - from_pos[0]
                dy = to_pos[1] - from_pos[1]
                dist = np.sqrt(dx**2 + dy**2)
                
                # 偏移（避开节点）
                offset = 0.5
                start = (from_pos[0] + offset * dx / dist, from_pos[1] + offset * dy / dist)
                end = (to_pos[0] - offset * dx / dist, to_pos[1] - offset * dy / dist)
                
                arrow = FancyArrowPatch(
                    start, end,
                    arrowstyle="->",
                    mutation_scale=20,
                    linewidth=1.5,
                    color="gray",
                    alpha=0.7
                )
                ax.add_patch(arrow)
                
                # 标签
                if label:
                    mid_x = (start[0] + end[0]) / 2
                    mid_y = (start[1] + end[1]) / 2
                    ax.text(mid_x, mid_y + 0.2, label, ha="center", fontsize=self._style.font_size - 3, 
                           bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8))
        
        # 设置范围
        all_x = [pos[0] for pos in positions]
        all_y = [pos[1] for pos in positions]
        ax.set_xlim(min(all_x) - 1, max(all_x) + 1)
        ax.set_ylim(min(all_y) - 1, max(all_y) + 1)
        ax.set_aspect("equal")
        ax.axis("off")
        
        title = data.get("title", "Data Flow Graph")
        ax.set_title(title, color=self._style.fg_color, fontsize=self._style.font_size + 2, pad=20)
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_modular(
        self,
        data: Dict[str, Any],
        layout: str,
        **kwargs
    ) -> RenderOutput:
        """渲染模块化结构"""
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, FancyBboxPatch
        
        fig, ax = self._create_figure()
        
        modules = data.get("modules", [])
        
        # 简单网格布局
        cols = int(np.ceil(np.sqrt(len(modules))))
        rows = int(np.ceil(len(modules) / cols))
        
        for i, module in enumerate(modules):
            row = i // cols
            col = i % cols
            
            x = col * 3
            y = (rows - row - 1) * 2
            
            name = module.get("name", f"Module {i}")
            color = module.get("color", "lightblue")
            
            rect = FancyBboxPatch(
                (x - 1, y - 0.5),
                2, 1,
                boxstyle="round,pad=0.2",
                facecolor=color,
                edgecolor="black",
                linewidth=2,
                alpha=0.8
            )
            ax.add_patch(rect)
            
            ax.text(x, y, name, ha="center", va="center", fontsize=self._style.font_size, weight="bold")
        
        ax.set_xlim(-1, cols * 3)
        ax.set_ylim(-1, rows * 2)
        ax.set_aspect("equal")
        ax.axis("off")
        
        title = data.get("title", "Modular Architecture")
        ax.set_title(title, color=self._style.fg_color, fontsize=self._style.font_size + 2, pad=20)
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _layout_hierarchical(self, layers: List[Dict]) -> List[Tuple[float, float]]:
        """层次布局"""
        positions = []
        x = 0
        
        for i, layer in enumerate(layers):
            # 简单的水平布局，可以扩展为更复杂的层次结构
            y = 0
            positions.append((x, y))
            x += 3
        
        return positions
    
    def _layout_linear(self, layers: List[Dict]) -> List[Tuple[float, float]]:
        """线性布局"""
        positions = []
        x = 0
        
        for i, layer in enumerate(layers):
            y = 0
            positions.append((x, y))
            x += 3
        
        return positions
    
    def _layout_graph(self, nodes: List[Dict], edges: List[Dict]) -> List[Tuple[float, float]]:
        """图自动布局（简化版，可以使用更复杂的算法如 spring layout）"""
        n = len(nodes)
        
        if n <= 4:
            # 小图：简单网格
            positions = [(0, 0), (3, 0), (0, -2), (3, -2)][:n]
        else:
            # 大图：圆形布局
            import math
            radius = n * 0.5
            positions = []
            for i in range(n):
                angle = 2 * math.pi * i / n
                x = radius * math.cos(angle)
                y = radius * math.sin(angle)
                positions.append((x, y))
        
        return positions
    
    def _get_layer_color(self, layer_type: str) -> str:
        """获取层颜色"""
        color_map = {
            "input": "#FFE4B5",
            "dense": "#ADD8E6",
            "conv": "#90EE90",
            "pool": "#FFB6C1",
            "dropout": "#DDA0DD",
            "output": "#F0E68C",
        }
        return color_map.get(layer_type.lower(), "#CCCCCC")
    
    def _get_node_color(self, node_type: str) -> str:
        """获取节点颜色"""
        color_map = {
            "input": "#90EE90",
            "output": "#FFB6C1",
            "process": "#ADD8E6",
            "decision": "#FFE4B5",
        }
        return color_map.get(node_type.lower(), "#CCCCCC")
    
    def _figure_to_output(self, fig) -> RenderOutput:
        """将 figure 转换为输出"""
        fig.canvas.draw()
        width, height = fig.canvas.get_width_height()
        
        return RenderOutput(
            data=fig,
            format="matplotlib",
            width=width,
            height=height,
            dpi=self._style.dpi,
        )
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ArchitectureRenderer":
        """从字典反序列化"""
        style = RenderStyle.from_dict(data.get("style", {}))
        theme_data = data.get("theme")
        theme = RenderTheme.from_dict(theme_data) if theme_data else None
        
        renderer = cls(style=style, theme=theme)
        renderer.set_params(**data.get("params", {}))
        
        return renderer

