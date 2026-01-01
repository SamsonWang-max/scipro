"""
架构导出
Architecture Export

导出网络架构为多种格式
"""

from typing import Optional, Dict, Any
from pathlib import Path
from PyQt6.QtGui import QPixmap

from .network_graph import NetworkGraph
from .architecture_renderer import ArchitectureRenderer

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ArchitectureExporter:
    """架构导出器"""
    
    def __init__(self, renderer: Optional[ArchitectureRenderer] = None):
        """
        初始化导出器
        
        Args:
            renderer: 架构渲染器
        """
        self._renderer = renderer or ArchitectureRenderer()
    
    def export_image(
        self,
        graph: NetworkGraph,
        output_path: Path,
        format: str = "png",
        width: int = 1920,
        height: int = 1080,
        dpi: int = 300
    ) -> bool:
        """
        导出为图像
        
        Args:
            graph: 网络图
            output_path: 输出路径
            format: 格式（png, jpg, tiff）
            width: 宽度
            height: 高度
            dpi: DPI
            
        Returns:
            是否成功
        """
        try:
            pixmap = self._renderer.render_to_image(graph, width, height, dpi)
            
            success = pixmap.save(str(output_path), format.upper())
            
            if success:
                logger.info(f"架构已导出为图像: {output_path}")
            return success
            
        except Exception as e:
            logger.error(f"导出图像失败: {e}")
            return False
    
    def export_svg(
        self,
        graph: NetworkGraph,
        output_path: Path,
        width: int = 1920,
        height: int = 1080
    ) -> bool:
        """
        导出为 SVG
        
        Args:
            graph: 网络图
            output_path: 输出路径
            width: 宽度
            height: 高度
            
        Returns:
            是否成功
        """
        try:
            svg_content = self._generate_svg(graph, width, height)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(svg_content)
            
            logger.info(f"架构已导出为 SVG: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出 SVG 失败: {e}")
            return False
    
    def export_tikz(
        self,
        graph: NetworkGraph,
        output_path: Path
    ) -> bool:
        """
        导出为 LaTeX TikZ
        
        Args:
            graph: 网络图
            output_path: 输出路径
            
        Returns:
            是否成功
        """
        try:
            tikz_content = self._generate_tikz(graph)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(tikz_content)
            
            logger.info(f"架构已导出为 TikZ: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出 TikZ 失败: {e}")
            return False
    
    def export_markdown(
        self,
        graph: NetworkGraph,
        output_path: Path
    ) -> bool:
        """
        导出为 Markdown 表格
        
        Args:
            graph: 网络图
            output_path: 输出路径
            
        Returns:
            是否成功
        """
        try:
            md_content = self._generate_markdown(graph)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            logger.info(f"架构已导出为 Markdown: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出 Markdown 失败: {e}")
            return False
    
    def _generate_svg(self, graph: NetworkGraph, width: int, height: int) -> str:
        """生成 SVG 内容"""
        # TODO: 实现 SVG 生成
        svg_lines = [
            f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
            '</svg>'
        ]
        return '\n'.join(svg_lines)
    
    def _generate_tikz(self, graph: NetworkGraph) -> str:
        """生成 TikZ 代码"""
        tikz_lines = [
            "\\begin{tikzpicture}",
        ]
        
        # 生成节点
        for node in graph.nodes.values():
            tikz_lines.append(
                f"\\node[{node.node_type.value}] ({node.node_id}) "
                f"{{{node.get_display_name()}}};"
            )
        
        # 生成边
        for edge in graph.edges.values():
            tikz_lines.append(
                f"\\draw[->] ({edge.source_id}) -- ({edge.target_id});"
            )
        
        tikz_lines.append("\\end{tikzpicture}")
        
        return '\n'.join(tikz_lines)
    
    def _generate_markdown(self, graph: NetworkGraph) -> str:
        """生成 Markdown 表格"""
        md_lines = [
            "# 网络架构",
            "",
            f"**网络名称**: {graph.name}",
            f"**总参数量**: {graph.get_total_params():,}",
            f"**总计算量**: {graph.get_total_flops():,} FLOPs",
            "",
            "## 层信息",
            "",
            "| 层名称 | 类型 | 参数量 | 输入尺寸 | 输出尺寸 |",
            "|--------|------|--------|----------|----------|",
        ]
        
        for node in graph.nodes.values():
            input_shape = "×".join(str(s) for s in node.input_shape) if node.input_shape else "-"
            output_shape = "×".join(str(s) for s in node.output_shape) if node.output_shape else "-"
            
            md_lines.append(
                f"| {node.name} | {node.node_type.value} | "
                f"{node.param_count:,} | {input_shape} | {output_shape} |"
            )
        
        return '\n'.join(md_lines)

