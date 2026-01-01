"""
渲染引擎
Render Engine

负责图表和可视化的渲染
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import matplotlib
matplotlib.use("QtAgg")  # 使用 Qt 后端
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

from src.utils.logger import get_logger, LoggerMixin

logger = get_logger(__name__)


class ChartType(Enum):
    """图表类型枚举"""
    LINE = auto()
    SCATTER = auto()
    BAR = auto()
    HISTOGRAM = auto()
    PIE = auto()
    HEATMAP = auto()
    CONTOUR = auto()
    SURFACE_3D = auto()
    BOXPLOT = auto()
    VIOLIN = auto()
    AREA = auto()
    POLAR = auto()


@dataclass
class RenderStyle:
    """渲染样式配置"""
    # 颜色相关
    colors: List[str] = field(default_factory=lambda: [
        "#2E86AB", "#A23B72", "#F18F01", "#C73E1D", "#3B1F2B",
        "#95C623", "#5D536B", "#E8AA14", "#1B998B", "#FF6B6B"
    ])
    background_color: str = "#FFFFFF"
    grid_color: str = "#E0E0E0"
    
    # 字体相关
    font_family: str = "sans-serif"
    title_size: int = 14
    label_size: int = 12
    tick_size: int = 10
    legend_size: int = 10
    
    # 线条相关
    line_width: float = 1.5
    marker_size: float = 6.0
    
    # 其他
    dpi: int = 100
    grid_visible: bool = True
    legend_visible: bool = True


@dataclass
class RenderContext:
    """渲染上下文"""
    figure: Figure
    axes: Union[Axes, np.ndarray]
    canvas: Optional[FigureCanvasQTAgg] = None
    style: RenderStyle = field(default_factory=RenderStyle)


class ChartRenderer(ABC):
    """
    图表渲染器基类
    
    定义图表渲染的通用接口
    """
    
    @property
    @abstractmethod
    def chart_type(self) -> ChartType:
        """返回图表类型"""
        pass
    
    @abstractmethod
    def render(
        self,
        context: RenderContext,
        data: Any,
        **kwargs
    ) -> None:
        """
        渲染图表
        
        Args:
            context: 渲染上下文
            data: 数据
            **kwargs: 额外参数
        """
        pass
    
    def apply_style(self, context: RenderContext) -> None:
        """应用样式到上下文"""
        style = context.style
        
        # 设置字体
        plt.rcParams["font.family"] = style.font_family
        plt.rcParams["font.size"] = style.label_size
        
        # 设置背景
        context.figure.set_facecolor(style.background_color)
        
        if isinstance(context.axes, np.ndarray):
            for ax in context.axes.flat:
                self._style_axes(ax, style)
        else:
            self._style_axes(context.axes, style)
            
    def _style_axes(self, ax: Axes, style: RenderStyle) -> None:
        """应用样式到坐标轴"""
        ax.set_facecolor(style.background_color)
        ax.grid(style.grid_visible, color=style.grid_color, linestyle="--", alpha=0.7)
        ax.tick_params(labelsize=style.tick_size)


class LineChartRenderer(ChartRenderer):
    """折线图渲染器"""
    
    @property
    def chart_type(self) -> ChartType:
        return ChartType.LINE
    
    def render(
        self,
        context: RenderContext,
        data: Any,
        x: Optional[Any] = None,
        labels: Optional[List[str]] = None,
        title: str = "",
        xlabel: str = "",
        ylabel: str = "",
        **kwargs
    ) -> None:
        self.apply_style(context)
        ax = context.axes
        style = context.style
        
        # 处理数据
        if isinstance(data, dict):
            for i, (label, y_data) in enumerate(data.items()):
                color = style.colors[i % len(style.colors)]
                x_data = x if x is not None else np.arange(len(y_data))
                ax.plot(x_data, y_data, label=label, color=color, 
                       linewidth=style.line_width, **kwargs)
        else:
            color = style.colors[0]
            x_data = x if x is not None else np.arange(len(data))
            ax.plot(x_data, data, color=color, linewidth=style.line_width, **kwargs)
        
        # 设置标签
        if title:
            ax.set_title(title, fontsize=style.title_size)
        if xlabel:
            ax.set_xlabel(xlabel, fontsize=style.label_size)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=style.label_size)
            
        if style.legend_visible and isinstance(data, dict):
            ax.legend(fontsize=style.legend_size)


class ScatterChartRenderer(ChartRenderer):
    """散点图渲染器"""
    
    @property
    def chart_type(self) -> ChartType:
        return ChartType.SCATTER
    
    def render(
        self,
        context: RenderContext,
        data: Any,
        x: Optional[Any] = None,
        c: Optional[Any] = None,
        s: Optional[Any] = None,
        title: str = "",
        xlabel: str = "",
        ylabel: str = "",
        colorbar: bool = False,
        **kwargs
    ) -> None:
        self.apply_style(context)
        ax = context.axes
        style = context.style
        
        x_data = x if x is not None else np.arange(len(data))
        scatter = ax.scatter(
            x_data, data, 
            c=c, s=s or style.marker_size ** 2,
            alpha=0.7, **kwargs
        )
        
        if colorbar and c is not None:
            context.figure.colorbar(scatter, ax=ax)
        
        if title:
            ax.set_title(title, fontsize=style.title_size)
        if xlabel:
            ax.set_xlabel(xlabel, fontsize=style.label_size)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=style.label_size)


class RenderEngine(LoggerMixin):
    """
    渲染引擎
    
    管理图表渲染器，协调渲染流程
    """
    
    def __init__(self):
        """初始化渲染引擎"""
        self._renderers: Dict[ChartType, ChartRenderer] = {}
        self._default_style = RenderStyle()
        self._figures: Dict[str, Figure] = {}
        
        # 注册内置渲染器
        self._register_builtin_renderers()
        
        self.logger.info("渲染引擎初始化完成")
        
    def _register_builtin_renderers(self) -> None:
        """注册内置渲染器"""
        self.register_renderer(LineChartRenderer())
        self.register_renderer(ScatterChartRenderer())
        
    def register_renderer(self, renderer: ChartRenderer) -> None:
        """
        注册图表渲染器
        
        Args:
            renderer: 渲染器实例
        """
        self._renderers[renderer.chart_type] = renderer
        self.logger.debug(f"注册渲染器: {renderer.chart_type.name}")
        
    def create_figure(
        self,
        name: str,
        figsize: Tuple[float, float] = (10, 6),
        nrows: int = 1,
        ncols: int = 1,
        style: Optional[RenderStyle] = None,
    ) -> RenderContext:
        """
        创建图表画布
        
        Args:
            name: 图表名称
            figsize: 图表尺寸
            nrows: 子图行数
            ncols: 子图列数
            style: 渲染样式
            
        Returns:
            渲染上下文
        """
        style = style or self._default_style
        
        fig, axes = plt.subplots(nrows, ncols, figsize=figsize, dpi=style.dpi)
        canvas = FigureCanvasQTAgg(fig)
        
        context = RenderContext(
            figure=fig,
            axes=axes,
            canvas=canvas,
            style=style,
        )
        
        self._figures[name] = fig
        
        return context
        
    def render(
        self,
        chart_type: ChartType,
        context: RenderContext,
        data: Any,
        **kwargs
    ) -> None:
        """
        渲染图表
        
        Args:
            chart_type: 图表类型
            context: 渲染上下文
            data: 数据
            **kwargs: 额外参数
        """
        if chart_type not in self._renderers:
            raise ValueError(f"未注册的图表类型: {chart_type}")
            
        renderer = self._renderers[chart_type]
        renderer.render(context, data, **kwargs)
        
        # 更新画布
        if context.canvas:
            context.canvas.draw()
            
    def export(
        self,
        context: RenderContext,
        file_path: Union[str, Path],
        format: Optional[str] = None,
        dpi: Optional[int] = None,
        **kwargs
    ) -> None:
        """
        导出图表
        
        Args:
            context: 渲染上下文
            file_path: 输出路径
            format: 输出格式
            dpi: 分辨率
            **kwargs: 额外参数
        """
        file_path = Path(file_path)
        
        if format is None:
            format = file_path.suffix.lstrip(".")
            
        if dpi is None:
            dpi = context.style.dpi
            
        context.figure.savefig(
            file_path,
            format=format,
            dpi=dpi,
            bbox_inches="tight",
            **kwargs
        )
        
        self.logger.info(f"图表已导出: {file_path}")
        
    def close_figure(self, name: str) -> None:
        """关闭图表"""
        if name in self._figures:
            plt.close(self._figures[name])
            del self._figures[name]
            
    def close_all(self) -> None:
        """关闭所有图表"""
        plt.close("all")
        self._figures.clear()
        
    @property
    def default_style(self) -> RenderStyle:
        """获取默认样式"""
        return self._default_style
        
    @default_style.setter
    def default_style(self, style: RenderStyle) -> None:
        """设置默认样式"""
        self._default_style = style

