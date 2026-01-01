"""数据集统计表"""
from typing import List, Dict, Any
from ..table_model import Table

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_dataset_statistics_table(
    datasets: List[str],
    statistics: Dict[str, Dict[str, Any]]
) -> Table:
    """
    创建数据集统计表
    
    Args:
        datasets: 数据集名称列表
        statistics: 统计信息 {dataset: {stat_name: value}}
        
    Returns:
        表格对象
    """
    table = Table(name="Dataset Statistics")
    table.set_header_row_count(1)
    
    # 获取所有统计指标
    all_stats = set()
    for stats_dict in statistics.values():
        all_stats.update(stats_dict.keys())
    stat_names = sorted(list(all_stats))
    
    # 创建列
    table.add_column()  # 数据集列
    for _ in stat_names:
        table.add_column()
    
    # 表头
    table.set_cell(0, 0, "Dataset")
    for i, stat_name in enumerate(stat_names):
        table.set_cell(0, i + 1, stat_name)
    
    # 数据行
    for dataset in datasets:
        row_idx = table.get_row_count()
        table.add_row()
        table.set_cell(row_idx, 0, dataset)
        
        for i, stat_name in enumerate(stat_names):
            value = statistics.get(dataset, {}).get(stat_name, "")
            table.set_cell(row_idx, i + 1, value)
    
    return table

