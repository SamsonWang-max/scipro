"""数值编辑器"""
from typing import Optional
import re
from PyQt6.QtWidgets import QDoubleSpinBox, QSpinBox, QComboBox, QHBoxLayout
from PyQt6.QtCore import Qt

from .base_editor import BaseEditor


class NumberEditor(BaseEditor):
    """数值输入编辑器（支持单位、范围、步进、表达式）"""
    
    def __init__(
        self,
        label: str = "",
        min_value: float = -999999.0,
        max_value: float = 999999.0,
        step: float = 1.0,
        decimals: int = 2,
        is_int: bool = False,
        units: Optional[list] = None,
        allow_expression: bool = True,
        parent=None
    ):
        """
        初始化数值编辑器
        
        Args:
            label: 标签
            min_value: 最小值
            max_value: 最大值
            step: 步进
            decimals: 小数位数
            is_int: 是否整数
            units: 单位列表（如 ["px", "pt", "inch"]）
            allow_expression: 是否允许表达式
            parent: 父部件
        """
        self._min_value = min_value
        self._max_value = max_value
        self._step = step
        self._decimals = decimals
        self._is_int = is_int
        self._units = units or []
        self._allow_expression = allow_expression
        self._current_unit = self._units[0] if self._units else None
        
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        if self._is_int:
            self._spinbox = QSpinBox(self)
            self._spinbox.setRange(int(self._min_value), int(self._max_value))
            self._spinbox.setSingleStep(int(self._step))
        else:
            self._spinbox = QDoubleSpinBox(self)
            self._spinbox.setRange(self._min_value, self._max_value)
            self._spinbox.setSingleStep(self._step)
            self._spinbox.setDecimals(self._decimals)
        
        self._spinbox.valueChanged.connect(self.emit_value_changed)
        layout.addWidget(self._spinbox)
        
        # 单位选择
        if self._units:
            self._unit_combo = QComboBox(self)
            self._unit_combo.addItems(self._units)
            self._unit_combo.currentTextChanged.connect(self._on_unit_changed)
            layout.addWidget(self._unit_combo)
    
    def _evaluate_expression(self, text: str) -> Optional[float]:
        """计算表达式"""
        if not self._allow_expression:
            return None
        
        try:
            import ast
            # 移除空格
            text = text.replace(" ", "")
            
            # 使用 ast 安全解析表达式
            # 仅允许数字、运算符和基本数学常量
            allowed_names = {
                "pi": 3.141592653589793,
                "e": 2.718281828459045,
            }
            
            node = ast.parse(text, mode='eval')
            
            def evaluate(node):
                if isinstance(node, ast.Expression):
                    return evaluate(node.body)
                elif isinstance(node, ast.Constant):
                    return node.value
                elif isinstance(node, ast.BinOp):
                    left = evaluate(node.left)
                    right = evaluate(node.right)
                    if isinstance(node.op, ast.Add):
                        return left + right
                    elif isinstance(node.op, ast.Sub):
                        return left - right
                    elif isinstance(node.op, ast.Mult):
                        return left * right
                    elif isinstance(node.op, ast.Div):
                        return left / right
                    elif isinstance(node.op, ast.Pow):
                        return left ** right
                elif isinstance(node, ast.Name):
                    if node.id in allowed_names:
                        return allowed_names[node.id]
                elif isinstance(node, ast.UnaryOp):
                    if isinstance(node.op, ast.USub):
                        return -evaluate(node.operand)
                    elif isinstance(node.op, ast.UAdd):
                        return evaluate(node.operand)
                raise ValueError("不支持的表达式")
            
            result = evaluate(node)
            return float(result)
        except Exception:
            return None
    
    def _on_unit_changed(self, unit: str) -> None:
        """单位改变"""
        self._current_unit = unit
        # TODO: 实现单位转换
        self.emit_value_changed()
    
    def get_value(self) -> float:
        """获取值"""
        return self._spinbox.value()
    
    def set_value(self, value) -> None:
        """设置值"""
        if isinstance(value, str) and self._allow_expression:
            # 尝试解析表达式
            evaluated = self._evaluate_expression(value)
            if evaluated is not None:
                value = evaluated
        
        if value is not None:
            self._spinbox.setValue(float(value))
    
    def set_range(self, min_value: float, max_value: float) -> None:
        """设置范围"""
        self._min_value = min_value
        self._max_value = max_value
        self._spinbox.setRange(min_value, max_value)

