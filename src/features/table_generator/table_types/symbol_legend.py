"""符号说明表"""
from typing import List, Dict, Any
from ..table_model import Table

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_symbol_legend_table(
    symbols: List[Dict[str, Any]]
) -> Table:
    """
    创建符号说明表
    
    Args:
        symbols: 符号列表，每个符号包含 symbol, description 等
        
    Returns:
        表格对象
    """
    table = Table(name="Symbol Legend")
    table.set_header_row_count(1)
    
    # 创建列
    table.add_column()  # 符号
    table.add_column()  # 说明
    
    # 表头
    table.set_cell(0, 0, "Symbol")
    table.set_cell(0, 1, "Description")
    
    # 数据行
    for symbol in symbols:
        row_idx = table.get_row_count()
        table.add_row()
        
        table.set_cell(row_idx, 0, symbol.get("symbol", ""))
        table.set_cell(row_idx, 1, symbol.get("description", ""))
    
    return table

