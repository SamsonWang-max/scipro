"""
可视化渲染引擎模块
Visualization Rendering Engine Module

提供完整的可视化渲染功能，支持图像、标注、图表、架构图等渲染。
"""

# 从父目录的 render_engine.py 导入 RenderEngine 和 RenderContext（如果存在）
try:
    from pathlib import Path
    import importlib.util
    parent_dir = Path(__file__).parent.parent
    render_engine_file = parent_dir / "render_engine.py"
    if render_engine_file.exists():
        spec = importlib.util.spec_from_file_location(
            "core_render_engine",
            render_engine_file
        )
        if spec and spec.loader:
            render_engine_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(render_engine_module)
            RenderEngine = render_engine_module.RenderEngine
            RenderContext = render_engine_module.RenderContext
        else:
            # 如果加载失败，创建一个占位符
            RenderEngine = None
            RenderContext = None
    else:
        RenderEngine = None
        RenderContext = None
except Exception:
    RenderEngine = None
    RenderContext = None

from .base_renderer import BaseRenderer, RenderOutput, RenderStyle, RenderTheme, RenderError
from .image_renderer import ImageRenderer
from .annotation_renderer import AnnotationRenderer
from .chart_renderer import ChartRenderer
from .architecture_renderer import ArchitectureRenderer
from .composite_renderer import CompositeRenderer

__all__ = [
    # Engine
    "RenderEngine",
    "RenderContext",
    # Base
    "BaseRenderer",
    "RenderOutput",
    "RenderStyle",
    "RenderTheme",
    "RenderError",
    # Renderers
    "ImageRenderer",
    "AnnotationRenderer",
    "ChartRenderer",
    "ArchitectureRenderer",
    "CompositeRenderer",
]

