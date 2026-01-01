"""
流水线参数化
Pipeline Parameterization

支持参数定义和使用
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import re

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ParameterDefinition:
    """参数定义"""
    name: str
    param_type: type  # int, float, str, bool, list, etc.
    default_value: Any = None
    description: str = ""
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    choices: Optional[List[Any]] = None
    
    def validate_value(self, value: Any) -> tuple[bool, Optional[str]]:
        """
        验证值
        
        Returns:
            (是否有效, 错误消息)
        """
        # 类型检查
        if not isinstance(value, self.param_type):
            try:
                value = self.param_type(value)
            except (ValueError, TypeError):
                return False, f"值类型错误，期望 {self.param_type.__name__}"
        
        # 范围检查
        if self.min_value is not None and value < self.min_value:
            return False, f"值小于最小值 {self.min_value}"
        if self.max_value is not None and value > self.max_value:
            return False, f"值大于最大值 {self.max_value}"
        
        # 选择检查
        if self.choices is not None and value not in self.choices:
            return False, f"值不在允许的选择中: {self.choices}"
        
        return True, None


class PipelineParams:
    """流水线参数"""
    
    def __init__(self):
        """初始化参数管理器"""
        self._definitions: Dict[str, ParameterDefinition] = {}
        self._values: Dict[str, Any] = {}
    
    def define_parameter(self, param_def: ParameterDefinition) -> None:
        """
        定义参数
        
        Args:
            param_def: 参数定义
        """
        self._definitions[param_def.name] = param_def
        if param_def.default_value is not None:
            self._values[param_def.name] = param_def.default_value
    
    def set_parameter(self, name: str, value: Any) -> tuple[bool, Optional[str]]:
        """
        设置参数值
        
        Args:
            name: 参数名称
            value: 参数值
            
        Returns:
            (是否成功, 错误消息)
        """
        if name not in self._definitions:
            return False, f"参数未定义: {name}"
        
        param_def = self._definitions[name]
        is_valid, error = param_def.validate_value(value)
        
        if is_valid:
            self._values[name] = value
            return True, None
        else:
            return False, error
    
    def get_parameter(self, name: str, default: Any = None) -> Any:
        """
        获取参数值
        
        Args:
            name: 参数名称
            default: 默认值
            
        Returns:
            参数值
        """
        return self._values.get(name, default)
    
    def resolve_references(self, text: str) -> str:
        """
        解析参数引用
        
        Args:
            text: 包含参数引用的文本（如 "output_{param_name}"）
            
        Returns:
            解析后的文本
        """
        # 支持 {param_name} 格式的引用
        pattern = r'\{([^}]+)\}'
        
        def replace_match(match):
            param_name = match.group(1)
            value = self.get_parameter(param_name)
            return str(value) if value is not None else match.group(0)
        
        return re.sub(pattern, replace_match, text)
    
    def resolve_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析配置中的参数引用
        
        Args:
            config: 配置字典
            
        Returns:
            解析后的配置
        """
        resolved = {}
        
        for key, value in config.items():
            if isinstance(value, str):
                resolved[key] = self.resolve_references(value)
            elif isinstance(value, dict):
                resolved[key] = self.resolve_config(value)
            elif isinstance(value, list):
                resolved[key] = [
                    self.resolve_references(item) if isinstance(item, str) else item
                    for item in value
                ]
            else:
                resolved[key] = value
        
        return resolved
    
    def get_all_parameters(self) -> Dict[str, Any]:
        """获取所有参数值"""
        return self._values.copy()
    
    def get_parameter_definitions(self) -> Dict[str, ParameterDefinition]:
        """获取所有参数定义"""
        return self._definitions.copy()
    
    def create_batch_values(self, param_name: str, values: List[Any]) -> List[Dict[str, Any]]:
        """
        创建批量参数值列表
        
        Args:
            param_name: 参数名称
            values: 参数值列表
            
        Returns:
            参数值字典列表
        """
        batch = []
        base_values = self._values.copy()
        
        for value in values:
            batch_values = base_values.copy()
            batch_values[param_name] = value
            batch.append(batch_values)
        
        return batch
    
    def create_range_values(self, param_name: str, start: Any, end: Any, step: Any = None) -> List[Dict[str, Any]]:
        """
        创建范围参数值列表
        
        Args:
            param_name: 参数名称
            start: 起始值
            end: 结束值
            step: 步长（None 表示自动）
            
        Returns:
            参数值字典列表
        """
        if step is None:
            if isinstance(start, int) and isinstance(end, int):
                step = 1
            else:
                step = (end - start) / 10
        
        values = []
        current = start
        while current <= end:
            values.append(current)
            current += step
            if isinstance(start, int) and isinstance(end, int):
                current = int(current)
        
        return self.create_batch_values(param_name, values)

