"""添加元素命令"""
from typing import Any, Optional
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class AddElementCommand(Command):
    """添加元素命令"""
    
    def __init__(
        self,
        canvas: Any,
        element: Any,
        description: str = "添加元素"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element: 元素对象
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element = element
        self._element_id: Optional[str] = None
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布添加元素
                # self._element_id = self._canvas.add_element(self._element)
                self._element_id = getattr(self._element, 'id', None)
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行添加元素命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas and self._element_id:
                # TODO: 调用画布删除元素
                # self._canvas.remove_element(self._element_id)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销添加元素命令失败: {e}")
            return False
    
    def get_element_id(self) -> Optional[str]:
        """获取元素 ID"""
        return self._element_id

