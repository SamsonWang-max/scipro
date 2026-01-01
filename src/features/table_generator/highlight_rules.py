"""
高亮规则
Highlight Rules

定义和应用高亮规则
"""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum

from .table_model import Cell, CellStyle

from src.utils.logger import get_logger

logger = get_logger(__name__)


class HighlightType(Enum):
    """高亮类型"""
    BEST = "best"  # 最优值
    SECOND_BEST = "second_best"  # 次优值
    SIGNIFICANCE = "significance"  # 显著性
    CONDITIONAL = "conditional"  # 条件高亮
    CUSTOM = "custom"  # 自定义


@dataclass
class HighlightRule:
    """高亮规则"""
    rule_type: HighlightType
    target: str  # "row", "column", "cell", "all"
    target_index: Optional[int] = None  # 目标索引（行/列索引）
    
    # 样式
    style: Optional[CellStyle] = None
    
    # 条件（用于条件高亮）
    condition: Optional[str] = None  # 条件表达式
    
    # 显著性标注
    significance_levels: Optional[Dict[float, str]] = None  # {p_value: "**"}
    
    # 自定义函数
    custom_function: Optional[Callable] = None
    
    def apply(self, table, cell: Cell, value: Any) -> bool:
        """
        应用规则
        
        Args:
            table: 表格对象
            cell: 单元格
            value: 单元格值
            
        Returns:
            是否应用了规则
        """
        if self.rule_type == HighlightType.BEST:
            return self._apply_best(table, cell, value)
        elif self.rule_type == HighlightType.SECOND_BEST:
            return self._apply_second_best(table, cell, value)
        elif self.rule_type == HighlightType.SIGNIFICANCE:
            return self._apply_significance(table, cell, value)
        elif self.rule_type == HighlightType.CONDITIONAL:
            return self._apply_conditional(table, cell, value)
        elif self.rule_type == HighlightType.CUSTOM:
            return self._apply_custom(table, cell, value)
        
        return False
    
    def _apply_best(self, table, cell: Cell, value: Any) -> bool:
        """应用最优值高亮"""
        if self.target == "row":
            row = table.rows[cell.row]
            values = self._extract_numeric_values(row.cells)
        elif self.target == "column":
            col = table.columns[cell.col]
            values = self._extract_numeric_values(col.get_cells(table))
        else:
            # 全部
            values = self._extract_all_numeric_values(table)
        
        if not values:
            return False
        
        best_value = max(values) if values else None
        if value == best_value:
            self._apply_style(cell, self.style)
            return True
        
        return False
    
    def _apply_second_best(self, table, cell: Cell, value: Any) -> bool:
        """应用次优值高亮"""
        if self.target == "row":
            row = table.rows[cell.row]
            values = self._extract_numeric_values(row.cells)
        elif self.target == "column":
            col = table.columns[cell.col]
            values = self._extract_numeric_values(col.get_cells(table))
        else:
            values = self._extract_all_numeric_values(table)
        
        if not values or len(values) < 2:
            return False
        
        sorted_values = sorted(set(values), reverse=True)
        second_best = sorted_values[1] if len(sorted_values) > 1 else None
        
        if value == second_best:
            self._apply_style(cell, self.style)
            return True
        
        return False
    
    def _apply_significance(self, table, cell: Cell, value: Any) -> bool:
        """应用显著性标注"""
        if not self.significance_levels:
            return False
        
        # 假设 value 是 p 值或包含 p 值
        p_value = self._extract_p_value(value)
        if p_value is None:
            return False
        
        # 查找对应的标注
        for level, marker in sorted(self.significance_levels.items(), reverse=True):
            if p_value <= level:
                # 添加标注到单元格内容
                cell.content = str(cell.content) + marker
                if self.style:
                    self._apply_style(cell, self.style)
                return True
        
        return False
    
    def _apply_conditional(self, table, cell: Cell, value: Any) -> bool:
        """应用条件高亮"""
        if not self.condition:
            return False
        
        try:
            # 安全的表达式求值
            safe_dict = {"value": value, "abs": abs, "min": min, "max": max}
            result = bool(eval(self.condition, {"__builtins__": {}}, safe_dict))
            
            if result and self.style:
                self._apply_style(cell, self.style)
                return True
        except Exception as e:
            logger.error(f"条件评估失败: {e}")
        
        return False
    
    def _apply_custom(self, table, cell: Cell, value: Any) -> bool:
        """应用自定义规则"""
        if self.custom_function:
            try:
                return self.custom_function(table, cell, value)
            except Exception as e:
                logger.error(f"自定义函数执行失败: {e}")
        return False
    
    def _extract_numeric_values(self, cells: List[Cell]) -> List[float]:
        """提取数值"""
        values = []
        for cell in cells:
            try:
                value = float(str(cell.content).replace(",", "").replace("%", ""))
                values.append(value)
            except:
                continue
        return values
    
    def _extract_all_numeric_values(self, table) -> List[float]:
        """提取所有数值"""
        values = []
        for row in table.rows:
            for cell in row.cells:
                try:
                    value = float(str(cell.content).replace(",", "").replace("%", ""))
                    values.append(value)
                except:
                    continue
        return values
    
    def _extract_p_value(self, value: Any) -> Optional[float]:
        """提取 p 值"""
        try:
            if isinstance(value, (int, float)):
                return float(value)
            elif isinstance(value, str):
                # 尝试从字符串中提取数字
                import re
                match = re.search(r'(\d+\.?\d*e?[+-]?\d*)', value)
                if match:
                    return float(match.group(1))
        except:
            pass
        return None
    
    def _apply_style(self, cell: Cell, style: CellStyle) -> None:
        """应用样式"""
        if not cell.style:
            cell.style = CellStyle()
        
        # 合并样式
        if style.font_bold:
            cell.style.font_bold = True
        if style.font_italic:
            cell.style.font_italic = True
        if style.font_color != "#000000":
            cell.style.font_color = style.font_color
        if style.background_color != "#FFFFFF":
            cell.style.background_color = style.background_color


class HighlightRuleManager:
    """高亮规则管理器"""
    
    def __init__(self):
        """初始化管理器"""
        self._rules: List[HighlightRule] = []
    
    def add_rule(self, rule: HighlightRule) -> None:
        """添加规则"""
        self._rules.append(rule)
    
    def remove_rule(self, index: int) -> bool:
        """删除规则"""
        if 0 <= index < len(self._rules):
            self._rules.pop(index)
            return True
        return False
    
    def apply_all(self, table) -> None:
        """应用所有规则到表格"""
        for row in table.rows:
            for cell in row.cells:
                value = self._parse_cell_value(cell.content)
                for rule in self._rules:
                    rule.apply(table, cell, value)
    
    def _parse_cell_value(self, content: Any) -> Any:
        """解析单元格值"""
        if isinstance(content, (int, float)):
            return content
        elif isinstance(content, str):
            try:
                # 尝试转换为数字
                return float(content.replace(",", "").replace("%", ""))
            except:
                return content
        return content
    
    def get_rules(self) -> List[HighlightRule]:
        """获取所有规则"""
        return self._rules.copy()

