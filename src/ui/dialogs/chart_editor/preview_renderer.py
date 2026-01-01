"""
预览渲染器
Preview Renderer

实时渲染图表预览
"""

from typing import Optional, Dict, Any
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QLabel
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QPainter

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PreviewRenderer(QWidget):
    """预览渲染器"""
    
    def __init__(self, parent=None):
        """初始化预览渲染器"""
        super().__init__(parent)
        
        self._chart_config: Optional[Dict[str, Any]] = None
        self._figure = None
        self._canvas = None
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        self._zoom_label = QLabel("缩放: 100%", self)
        toolbar_layout.addWidget(self._zoom_label)
        
        toolbar_layout.addStretch()
        
        self._export_btn = QPushButton("导出预览", self)
        self._export_btn.clicked.connect(self._on_export)
        toolbar_layout.addWidget(self._export_btn)
        
        layout.addLayout(toolbar_layout)
        
        # 预览区域（使用 Matplotlib）
        self._init_matplotlib_canvas()
        
        layout.addWidget(self._canvas)
    
    def _init_matplotlib_canvas(self) -> None:
        """初始化 Matplotlib 画布"""
        try:
            import matplotlib
            matplotlib.use('QtAgg')
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            from matplotlib.figure import Figure
            
            self._figure = Figure(figsize=(8, 6), dpi=100)
            self._canvas = FigureCanvasQTAgg(self._figure)
            self._canvas.setMinimumSize(600, 400)
            
        except ImportError:
            logger.warning("Matplotlib 不可用，使用占位符")
            # 创建占位符
            placeholder = QLabel("Matplotlib 未安装", self)
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("background-color: #f0f0f0; border: 1px solid #ccc;")
            self._canvas = placeholder
    
    def update_chart(self, config: Dict[str, Any]) -> None:
        """更新图表"""
        self._chart_config = config
        
        if self._figure is None:
            return
        
        try:
            # 清除当前图表
            self._figure.clear()
            
            # 根据配置创建图表
            chart_type = config.get("type", "line")
            
            if chart_type == "line":
                self._render_line_chart(config)
            elif chart_type == "bar":
                self._render_bar_chart(config)
            elif chart_type == "scatter":
                self._render_scatter_chart(config)
            elif chart_type == "heatmap":
                self._render_heatmap(config)
            # TODO: 添加其他图表类型
            
            # 应用坐标轴配置
            self._apply_axis_config(config)
            
            # 应用图例和标题配置
            self._apply_legend_title_config(config)
            
        # 刷新画布
        try:
            self._figure.tight_layout()
        except Exception:
            pass
        self._canvas.draw()
            
        except Exception as e:
            logger.error(f"渲染图表失败: {e}")
    
    def _render_line_chart(self, config: Dict[str, Any]) -> None:
        """渲染折线图"""
        ax = self._figure.add_subplot(111)
        
        data = config.get("data", {})
        series_list = config.get("series", [])
        
        for series in series_list:
            x_data = series.get("x", [])
            y_data = series.get("y", [])
            
            if x_data and y_data:
                ax.plot(
                    x_data, y_data,
                    label=series.get("name", ""),
                    color=series.get("color", "blue"),
                    linestyle=series.get("linestyle", "-"),
                    linewidth=series.get("linewidth", 1.5),
                    marker=series.get("marker", ""),
                    markersize=series.get("markersize", 0),
                )
        
        ax.set_xlabel(config.get("axes", {}).get("x", {}).get("title", "X"))
        ax.set_ylabel(config.get("axes", {}).get("y", {}).get("title", "Y"))
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _render_bar_chart(self, config: Dict[str, Any]) -> None:
        """渲染柱状图"""
        ax = self._figure.add_subplot(111)
        
        data = config.get("data", {})
        series_list = config.get("series", [])
        
        if series_list:
            series = series_list[0]
            x_data = series.get("x", [])
            y_data = series.get("y", [])
            
            if x_data and y_data:
                ax.bar(
                    x_data, y_data,
                    label=series.get("name", ""),
                    color=series.get("color", "blue"),
                )
        
        ax.set_xlabel(config.get("axes", {}).get("x", {}).get("title", "X"))
        ax.set_ylabel(config.get("axes", {}).get("y", {}).get("title", "Y"))
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
    
    def _render_scatter_chart(self, config: Dict[str, Any]) -> None:
        """渲染散点图"""
        ax = self._figure.add_subplot(111)
        
        series_list = config.get("series", [])
        
        for series in series_list:
            x_data = series.get("x", [])
            y_data = series.get("y", [])
            
            if x_data and y_data:
                ax.scatter(
                    x_data, y_data,
                    label=series.get("name", ""),
                    color=series.get("color", "blue"),
                    s=series.get("markersize", 50),
                    marker=series.get("marker", "o"),
                )
        
        ax.set_xlabel(config.get("axes", {}).get("x", {}).get("title", "X"))
        ax.set_ylabel(config.get("axes", {}).get("y", {}).get("title", "Y"))
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _render_heatmap(self, config: Dict[str, Any]) -> None:
        """渲染热力图"""
        ax = self._figure.add_subplot(111)
        
        data = config.get("data", {})
        import numpy as np
        
        # 示例数据
        if "matrix" in data:
            matrix = np.array(data["matrix"])
        else:
            matrix = np.random.rand(10, 10)
        
        im = ax.imshow(matrix, cmap='viridis', aspect='auto')
        self._figure.colorbar(im, ax=ax)
        
        ax.set_xlabel(config.get("axes", {}).get("x", {}).get("title", "X"))
        ax.set_ylabel(config.get("axes", {}).get("y", {}).get("title", "Y"))
    
    def _apply_axis_config(self, config: Dict[str, Any]) -> None:
        """应用坐标轴配置"""
        if not self._figure.axes:
            return
        
        ax = self._figure.axes[0]
        axes_config = config.get("axes", {})
        
        # X 轴
        x_config = axes_config.get("x", {})
        if x_config.get("range") != "auto":
            range_val = x_config.get("range")
            if isinstance(range_val, (list, tuple)) and len(range_val) == 2:
                ax.set_xlim(range_val)
        
        if x_config.get("scale") == "log":
            ax.set_xscale("log")
        
        # Y 轴
        y_config = axes_config.get("y", {})
        if y_config.get("range") != "auto":
            range_val = y_config.get("range")
            if isinstance(range_val, (list, tuple)) and len(range_val) == 2:
                ax.set_ylim(range_val)
        
        if y_config.get("scale") == "log":
            ax.set_yscale("log")
    
    def _apply_legend_title_config(self, config: Dict[str, Any]) -> None:
        """应用图例和标题配置"""
        if not self._figure.axes:
            return
        
        ax = self._figure.axes[0]
        
        # 标题
        title_config = config.get("title", {})
        if title_config.get("show") and title_config.get("text"):
            self._figure.suptitle(
                title_config.get("text"),
                fontsize=title_config.get("fontsize", 14),
            )
        
        # 图例
        legend_config = config.get("legend", {})
        if legend_config.get("show"):
            ax.legend(loc=legend_config.get("position", "upper right"))
    
    def _on_export(self) -> None:
        """导出预览"""
        if self._figure:
            from PyQt6.QtWidgets import QFileDialog
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出图表", "", "PNG 文件 (*.png);;PDF 文件 (*.pdf);;SVG 文件 (*.svg)"
            )
            if file_path:
                self._figure.savefig(file_path, dpi=300, bbox_inches='tight')

