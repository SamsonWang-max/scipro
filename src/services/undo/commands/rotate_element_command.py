"""旋转元素命令"""
from typing import Any
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class RotateElementCommand(Command):
    """旋转元素命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        old_angle: float,
        new_angle: float,
        description: str = "旋转元素"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            old_angle: 原角度
            new_angle: 新角度
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_id = element_id
        self._old_angle = old_angle
        self._new_angle = new_angle
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布旋转元素
                # self._canvas.set_element_rotation(self._element_id, self._new_angle)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行旋转元素命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas:
                # TODO: 恢复元素角度
                # self._canvas.set_element_rotation(self._element_id, self._old_angle)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销旋转元素命令失败: {e}")
            return False
    
    def can_merge(self, other: Command) -> bool:
        """检查是否可以合并"""
        if isinstance(other, RotateElementCommand):
            return (self._canvas == other._canvas and
                    self._element_id == other._element_id)
        return False
    
    def merge(self, other: Command) -> bool:
        """合并命令"""
        if not self.can_merge(other):
            return False
        
        other_cmd = other
        self._new_angle = other_cmd._new_angle
        return True

