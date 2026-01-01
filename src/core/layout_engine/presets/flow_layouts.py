"""流程图布局预设"""
from ..containers import FlowLayout, AbsoluteLayout
from ..layout_manager import LayoutManager

def create_method_flow_layout(
    manager: LayoutManager,
    canvas_width: float = 7.0,
    canvas_height: float = 4.0,
) -> FlowLayout:
    """创建方法流程图布局"""
    canvas = manager.create_canvas(
        width=canvas_width,
        height=canvas_height,
        unit="in",
        dpi=300.0,
    )
    
    flow = FlowLayout(name="MethodFlow", spacing=0.2)
    canvas.add_child(flow)
    
    content_rect = canvas.get_content_rect()
    flow.bounds = content_rect
    
    return flow

def create_architecture_layout(
    manager: LayoutManager,
    canvas_width: float = 7.0,
    canvas_height: float = 4.0,
) -> AbsoluteLayout:
    """创建网络架构图布局"""
    canvas = manager.create_canvas(
        width=canvas_width,
        height=canvas_height,
        unit="in",
        dpi=300.0,
    )
    
    layout = AbsoluteLayout(name="ArchitectureLayout")
    canvas.add_child(layout)
    
    content_rect = canvas.get_content_rect()
    layout.bounds = content_rect
    
    return layout

