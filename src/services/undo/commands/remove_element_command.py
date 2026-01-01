"""删除元素命令"""
from typing import Any, Optional
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class RemoveElementCommand(Command):
    """删除元素命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_id: str,
        element_data: Optional[dict] = None,
        description: str = "删除元素"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_id: 元素 ID
            element_data: 元素数据（用于恢复）
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_id = element_id
        self._element_data = element_data
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # 保存元素数据（如果未提供）
                if self._element_data is None:
                    # TODO: 从画布获取元素数据
                    # self._element_data = self._canvas.get_element_data(self._element_id)
                    pass
                
                # TODO: 调用画布删除元素
                # self._canvas.remove_element(self._element_id)
                pass
            
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行删除元素命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas and self._element_data:
                # TODO: 恢复元素
                # self._canvas.restore_element(self._element_id, self._element_data)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销删除元素命令失败: {e}")
            return False

