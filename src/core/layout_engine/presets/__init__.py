"""预设布局模块"""
from .paper_layouts import (
    create_single_column_layout,
    create_double_column_layout,
)
from .experiment_layouts import (
    create_comparison_layout,
    create_ablation_layout,
)
from .flow_layouts import (
    create_method_flow_layout,
    create_architecture_layout,
)

__all__ = [
    "create_single_column_layout",
    "create_double_column_layout",
    "create_comparison_layout",
    "create_ablation_layout",
    "create_method_flow_layout",
    "create_architecture_layout",
]

