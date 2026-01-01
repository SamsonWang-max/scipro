"""消融实验表"""
from typing import List, Dict, Any
from ..table_model import Table

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_ablation_table(
    components: List[str],
    metrics: List[str],
    data: Dict[str, Dict[str, float]]
) -> Table:
    """
    创建消融实验表
    
    Args:
        components: 组件名称列表
        metrics: 指标名称列表
        data: 数据字典 {component: {metric: value}}
        
    Returns:
        表格对象
    """
    table = Table(name="Ablation Study")
    table.set_header_row_count(1)
    
    # 创建列
    table.add_column()  # 组件列
    for _ in metrics:
        table.add_column()
    
    # 表头
    table.set_cell(0, 0, "Component")
    for i, metric in enumerate(metrics):
        table.set_cell(0, i + 1, metric)
    
    # 数据行
    for component in components:
        row_idx = table.get_row_count()
        table.add_row()
        table.set_cell(row_idx, 0, component)
        
        for i, metric in enumerate(metrics):
            value = data.get(component, {}).get(metric, 0.0)
            table.set_cell(row_idx, i + 1, value)
    
    return table

