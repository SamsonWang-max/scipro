"""属性修改命令"""
from typing import Any, Dict
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChangePropertyCommand(Command):
    """属性修改命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        property_name: str,
        old_value: Any,
        new_value: Any,
        description: Optional[str] = None
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            property_name: 属性名
            old_value: 原值
            new_value: 新值
            description: 命令描述（None 表示自动生成）
        """
        if description is None:
            description = f"修改 {property_name}"
        super().__init__(description)
        
        self._canvas = canvas
        self._element_id = element_id
        self._property_name = property_name
        self._old_value = old_value
        self._new_value = new_value
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布设置属性
                # self._canvas.set_element_property(self._element_id, self._property_name, self._new_value)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行属性修改命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas:
                # TODO: 恢复属性值
                # self._canvas.set_element_property(self._element_id, self._property_name, self._old_value)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销属性修改命令失败: {e}")
            return False
    
    def can_merge(self, other: Command) -> bool:
        """检查是否可以合并"""
        if isinstance(other, ChangePropertyCommand):
            return (self._canvas == other._canvas and
                    self._element_id == other._element_id and
                    self._property_name == other._property_name)
        return False
    
    def merge(self, other: Command) -> bool:
        """合并命令"""
        if not self.can_merge(other):
            return False
        
        other_cmd = other
        self._new_value = other_cmd._new_value
        return True


class ChangeMultiplePropertiesCommand(Command):
    """批量属性修改命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        old_properties: Dict[str, Any],
        new_properties: Dict[str, Any],
        description: str = "修改属性"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            old_properties: 原属性字典
            new_properties: 新属性字典
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_id = element_id
        self._old_properties = old_properties.copy()
        self._new_properties = new_properties.copy()
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 批量设置属性
                # for prop_name, prop_value in self._new_properties.items():
                #     self._canvas.set_element_property(self._element_id, prop_name, prop_value)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行批量属性修改命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas:
                # TODO: 恢复属性
                # for prop_name, prop_value in self._old_properties.items():
                #     self._canvas.set_element_property(self._element_id, prop_name, prop_value)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销批量属性修改命令失败: {e}")
            return False

