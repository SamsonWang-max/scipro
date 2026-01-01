"""性能对比表"""
from ..table_model import Table, Alignment

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_performance_comparison_table(
    methods: List[str],
    metrics: List[str],
    data: Dict[str, Dict[str, float]]
) -> Table:
    """
    创建性能对比表（多方法 × 多指标）
    
    Args:
        methods: 方法名称列表
        metrics: 指标名称列表
        data: 数据字典 {method: {metric: value}}
        
    Returns:
        表格对象
    """
    table = Table(name="Performance Comparison")
    table.set_header_row_count(1)
    
    # 创建列
    table.add_column()  # 方法列
    for _ in metrics:
        table.add_column()
    
    # 表头
    header_row = table.add_row(0)
    table.set_cell(0, 0, "Method")
    for i, metric in enumerate(metrics):
        table.set_cell(0, i + 1, metric)
    
    # 数据行
    for method in methods:
        row_idx = table.get_row_count()
        row = table.add_row()
        table.set_cell(row_idx, 0, method)
        
        for i, metric in enumerate(metrics):
            value = data.get(method, {}).get(metric, 0.0)
            table.set_cell(row_idx, i + 1, value)
    
    return table

