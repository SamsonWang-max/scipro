"""层级调整命令"""
from typing import Any, List
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ReorderCommand(Command):
    """层级调整命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        old_index: int,
        new_index: int,
        description: str = "调整层级"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            old_index: 原索引
            new_index: 新索引
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_id = element_id
        self._old_index = old_index
        self._new_index = new_index
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布调整层级
                # self._canvas.set_element_z_order(self._element_id, self._new_index)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行层级调整命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas:
                # TODO: 恢复层级
                # self._canvas.set_element_z_order(self._element_id, self._old_index)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销层级调整命令失败: {e}")
            return False

