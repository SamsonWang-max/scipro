"""调整大小命令"""
from typing import Any
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ResizeElementCommand(Command):
    """调整大小命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        old_width: float,
        old_height: float,
        new_width: float,
        new_height: float,
        description: str = "调整大小"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            old_width: 原宽度
            old_height: 原高度
            new_width: 新宽度
            new_height: 新高度
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_id = element_id
        self._old_width = old_width
        self._old_height = old_height
        self._new_width = new_width
        self._new_height = new_height
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布调整大小
                # self._canvas.set_element_size(self._element_id, self._new_width, self._new_height)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行调整大小命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas:
                # TODO: 恢复元素大小
                # self._canvas.set_element_size(self._element_id, self._old_width, self._old_height)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销调整大小命令失败: {e}")
            return False
    
    def can_merge(self, other: Command) -> bool:
        """检查是否可以合并"""
        if isinstance(other, ResizeElementCommand):
            return (self._canvas == other._canvas and
                    self._element_id == other._element_id)
        return False
    
    def merge(self, other: Command) -> bool:
        """合并命令"""
        if not self.can_merge(other):
            return False
        
        other_cmd = other
        self._new_width = other_cmd._new_width
        self._new_height = other_cmd._new_height
        return True

