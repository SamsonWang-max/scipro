"""实验布局预设"""
from typing import Optional
from ..containers import GridLayout, SubFigure
from ..layout_manager import LayoutManager

def create_comparison_layout(
    manager: LayoutManager,
    rows: int = 2,
    cols: int = 2,
    canvas_width: float = 7.0,
    canvas_height: float = 4.0,
) -> GridLayout:
    """创建对比实验布局（2×N, 3×N, 4×N 等）"""
    canvas = manager.create_canvas(
        width=canvas_width,
        height=canvas_height,
        unit="in",
        dpi=300.0,
    )
    
    grid = GridLayout(rows=rows, cols=cols, name="ComparisonGrid")
    canvas.add_child(grid)
    
    # 设置网格边界
    content_rect = canvas.get_content_rect()
    grid.bounds = content_rect
    
    return grid

def create_ablation_layout(
    manager: LayoutManager,
    num_variants: int = 4,
    canvas_width: float = 7.0,
    canvas_height: float = 4.0,
) -> GridLayout:
    """创建消融实验布局"""
    # 通常是一行多列
    grid = create_comparison_layout(
        manager,
        rows=1,
        cols=num_variants,
        canvas_width=canvas_width,
        canvas_height=canvas_height,
    )
    grid.name = "AblationGrid"
    return grid

