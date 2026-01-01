"""
数据绑定
Data Binding

绑定数据到表格单元格
"""

from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import re

from .table_model import Cell
from src.utils.logger import get_logger

logger = get_logger(__name__)


class BindingType(Enum):
    """绑定类型"""
    STATIC = "static"  # 静态值
    DATA_SOURCE = "data_source"  # 数据源
    STATISTICS = "statistics"  # 统计结果
    FORMULA = "formula"  # 公式
    FUNCTION = "function"  # 函数


@dataclass
class FormatRule:
    """格式化规则"""
    format_type: str  # "number", "percent", "scientific", "currency", "custom"
    decimal_places: int = 2
    thousands_separator: bool = True
    prefix: str = ""
    suffix: str = ""
    custom_format: Optional[str] = None  # 自定义格式字符串
    
    def format_value(self, value: Any) -> str:
        """格式化值"""
        if value is None:
            return ""
        
        try:
            if self.format_type == "number":
                if isinstance(value, (int, float)):
                    formatted = f"{value:,.{self.decimal_places}f}" if self.decimal_places > 0 else f"{value:,}"
                    if not self.thousands_separator:
                        formatted = formatted.replace(",", "")
                    return self.prefix + formatted + self.suffix
            
            elif self.format_type == "percent":
                if isinstance(value, (int, float)):
                    percent = value * 100
                    formatted = f"{percent:.{self.decimal_places}f}%"
                    return self.prefix + formatted + self.suffix
            
            elif self.format_type == "scientific":
                if isinstance(value, (int, float)):
                    formatted = f"{value:.{self.decimal_places}e}"
                    return self.prefix + formatted + self.suffix
            
            elif self.format_type == "currency":
                if isinstance(value, (int, float)):
                    formatted = f"{value:,.{self.decimal_places}f}"
                    return self.prefix + formatted + self.suffix
            
            elif self.format_type == "custom" and self.custom_format:
                # 简单的自定义格式化
                return self.custom_format.format(value=value)
            
            return str(value)
        
        except Exception as e:
            logger.error(f"格式化失败: {e}")
            return str(value)


@dataclass
class ConditionRule:
    """条件规则"""
    condition: str  # 条件表达式，如 "value > 0.5"
    style: Dict[str, Any]  # 条件满足时的样式
    format: Optional[FormatRule] = None  # 条件满足时的格式
    
    def evaluate(self, value: Any) -> bool:
        """评估条件"""
        try:
            # 安全的表达式求值
            safe_dict = {"value": value, "abs": abs, "min": min, "max": max}
            return bool(eval(self.condition, {"__builtins__": {}}, safe_dict))
        except:
            return False


class DataBinder:
    """数据绑定器"""
    
    def __init__(self, table):
        """
        初始化数据绑定器
        
        Args:
            table: 表格对象
        """
        self._table = table
        self._bindings: Dict[str, Dict[str, Any]] = {}
        self._data_sources: Dict[str, Any] = {}
        self._update_callbacks: List[Callable] = []
    
    def bind_data_source(
        self,
        binding_id: str,
        data_source: Any,
        row_index: Optional[int] = None,
        col_index: Optional[int] = None
    ) -> bool:
        """
        绑定数据源
        
        Args:
            binding_id: 绑定 ID
            data_source: 数据源（DataFrame, array, dict 等）
            row_index: 行索引（None 表示自动填充）
            col_index: 列索引（None 表示自动填充）
            
        Returns:
            是否成功
        """
        self._data_sources[binding_id] = data_source
        
        # 如果指定了位置，立即绑定
        if row_index is not None and col_index is not None:
            return self._bind_to_cell(binding_id, row_index, col_index)
        
        return True
    
    def bind_to_cell(
        self,
        binding_id: str,
        row: int,
        col: int,
        format_rule: Optional[FormatRule] = None,
        condition_rules: Optional[List[ConditionRule]] = None
    ) -> bool:
        """
        绑定到单元格
        
        Args:
            binding_id: 绑定 ID
            row: 行索引
            col: 列索引
            format_rule: 格式化规则
            condition_rules: 条件规则列表
            
        Returns:
            是否成功
        """
        if binding_id not in self._data_sources:
            logger.warning(f"数据源不存在: {binding_id}")
            return False
        
        cell = self._table.get_cell(row, col)
        if not cell:
            cell = self._table.set_cell(row, col, "")
        
        cell.binding_id = binding_id
        
        self._bindings[binding_id] = {
            "row": row,
            "col": col,
            "format_rule": format_rule,
            "condition_rules": condition_rules or [],
        }
        
        # 立即更新
        self._update_cell(cell)
        
        return True
    
    def bind_statistics(
        self,
        binding_id: str,
        statistics_data: Dict[str, Any],
        format_rule: Optional[FormatRule] = None
    ) -> bool:
        """
        绑定统计结果
        
        Args:
            binding_id: 绑定 ID
            statistics_data: 统计结果字典
            format_rule: 格式化规则
            
        Returns:
            是否成功
        """
        self._data_sources[binding_id] = {
            "type": "statistics",
            "data": statistics_data
        }
        return True
    
    def update_all(self) -> None:
        """更新所有绑定"""
        for binding_id, binding_info in self._bindings.items():
            row = binding_info["row"]
            col = binding_info["col"]
            cell = self._table.get_cell(row, col)
            if cell:
                self._update_cell(cell)
        
        # 触发更新回调
        for callback in self._update_callbacks:
            callback()
    
    def _bind_to_cell(self, binding_id: str, row: int, col: int) -> bool:
        """绑定到单元格（内部方法）"""
        return self.bind_to_cell(binding_id, row, col)
    
    def _update_cell(self, cell: Cell) -> None:
        """更新单元格内容"""
        if not cell.binding_id:
            return
        
        binding_info = self._bindings.get(cell.binding_id)
        if not binding_info:
            return
        
        data_source = self._data_sources.get(cell.binding_id)
        if data_source is None:
            return
        
        # 提取值
        value = self._extract_value(data_source, binding_info)
        
        # 应用格式化
        format_rule = binding_info.get("format_rule")
        if format_rule:
            formatted_value = format_rule.format_value(value)
        else:
            formatted_value = str(value) if value is not None else ""
        
        # 应用条件格式
        condition_rules = binding_info.get("condition_rules", [])
        for rule in condition_rules:
            if rule.evaluate(value):
                # 应用条件样式
                if rule.style and cell.style:
                    # TODO: 应用样式
                    pass
                if rule.format:
                    formatted_value = rule.format.format_value(value)
        
        cell.content = formatted_value
    
    def _extract_value(self, data_source: Any, binding_info: Dict[str, Any]) -> Any:
        """从数据源提取值"""
        # 处理不同类型的数据源
        if isinstance(data_source, dict):
            if data_source.get("type") == "statistics":
                # 统计结果
                stats = data_source.get("data", {})
                # TODO: 根据绑定信息提取特定统计值
                return stats
            else:
                # 普通字典
                return data_source
        
        elif hasattr(data_source, "iloc"):  # pandas DataFrame
            # DataFrame
            row_idx = binding_info.get("data_row", 0)
            col_idx = binding_info.get("data_col", 0)
            try:
                return data_source.iloc[row_idx, col_idx]
            except:
                return None
        
        elif isinstance(data_source, (list, tuple)):
            # 列表/数组
            idx = binding_info.get("data_index", 0)
            try:
                return data_source[idx]
            except:
                return None
        
        else:
            return data_source
    
    def add_update_callback(self, callback: Callable) -> None:
        """添加更新回调"""
        self._update_callbacks.append(callback)
    
    def remove_update_callback(self, callback: Callable) -> None:
        """移除更新回调"""
        if callback in self._update_callbacks:
            self._update_callbacks.remove(callback)

