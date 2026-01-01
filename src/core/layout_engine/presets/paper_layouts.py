"""论文布局预设"""
from typing import Optional
from ..base import Unit
from ..containers import Canvas, GridLayout
from ..layout_manager import LayoutManager

def create_single_column_layout(
    manager: LayoutManager,
    height: float = 4.0,
    margin: Optional[dict] = None,
    dpi: float = 300.0,
) -> Canvas:
    """创建单栏论文布局（宽度 3.5 英寸）"""
    if margin is None:
        margin = {"left": 0.1, "top": 0.1, "right": 0.1, "bottom": 0.1}
    
    canvas = manager.create_canvas(
        width=3.5,
        height=height,
        unit="in",
        dpi=dpi,
        margin=margin,
    )
    return canvas

def create_double_column_layout(
    manager: LayoutManager,
    height: float = 4.0,
    margin: Optional[dict] = None,
    dpi: float = 300.0,
) -> Canvas:
    """创建双栏论文布局（宽度 7 英寸）"""
    if margin is None:
        margin = {"left": 0.1, "top": 0.1, "right": 0.1, "bottom": 0.1}
    
    canvas = manager.create_canvas(
        width=7.0,
        height=height,
        unit="in",
        dpi=dpi,
        margin=margin,
    )
    return canvas

