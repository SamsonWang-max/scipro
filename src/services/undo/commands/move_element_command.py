"""移动元素命令"""
from typing import Any
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class MoveElementCommand(Command):
    """移动元素命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        old_x: float,
        old_y: float,
        new_x: float,
        new_y: float,
        description: str = "移动元素"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            old_x: 原 X 坐标
            old_y: 原 Y 坐标
            new_x: 新 X 坐标
            new_y: 新 Y 坐标
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_id = element_id
        self._old_x = old_x
        self._old_y = old_y
        self._new_x = new_x
        self._new_y = new_y
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布移动元素
                # self._canvas.set_element_position(self._element_id, self._new_x, self._new_y)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行移动元素命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas:
                # TODO: 恢复元素位置
                # self._canvas.set_element_position(self._element_id, self._old_x, self._old_y)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销移动元素命令失败: {e}")
            return False
    
    def can_merge(self, other: Command) -> bool:
        """检查是否可以合并"""
        if isinstance(other, MoveElementCommand):
            return (self._canvas == other._canvas and
                    self._element_id == other._element_id)
        return False
    
    def merge(self, other: Command) -> bool:
        """合并命令"""
        if not self.can_merge(other):
            return False
        
        # 更新新位置为目标命令的新位置
        other_cmd = other
        self._new_x = other_cmd._new_x
        self._new_y = other_cmd._new_y
        return True

