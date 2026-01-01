"""参数配置表"""
from typing import List, Dict, Any
from ..table_model import Table

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_parameter_config_table(
    parameters: List[Dict[str, Any]]
) -> Table:
    """
    创建参数配置表
    
    Args:
        parameters: 参数列表，每个参数包含 name, value, description 等
        
    Returns:
        表格对象
    """
    table = Table(name="Parameter Configuration")
    table.set_header_row_count(1)
    
    # 创建列
    table.add_column()  # 参数名
    table.add_column()  # 参数值
    table.add_column()  # 描述
    
    # 表头
    table.set_cell(0, 0, "Parameter")
    table.set_cell(0, 1, "Value")
    table.set_cell(0, 2, "Description")
    
    # 数据行
    for param in parameters:
        row_idx = table.get_row_count()
        table.add_row()
        
        table.set_cell(row_idx, 0, param.get("name", ""))
        table.set_cell(row_idx, 1, param.get("value", ""))
        table.set_cell(row_idx, 2, param.get("description", ""))
    
    return table

