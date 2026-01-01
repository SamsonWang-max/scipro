"""取消分组命令"""
from typing import Any, List, Optional
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class UngroupCommand(Command):
    """取消分组命令"""
    
    def __init__(
        self,
        canvas: Any,
        group_id: str,
        element_ids: Optional[List[str]] = None,
        description: str = "取消分组"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            group_id: 分组 ID
            element_ids: 分组内的元素 ID 列表（用于恢复）
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._group_id = group_id
        self._element_ids = element_ids
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # 保存元素 ID（如果未提供）
                if self._element_ids is None:
                    # TODO: 从画布获取分组内的元素
                    # self._element_ids = self._canvas.get_group_elements(self._group_id)
                    pass
                
                # TODO: 取消分组
                # self._canvas.ungroup(self._group_id)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行取消分组命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas and self._element_ids:
                # TODO: 恢复分组
                # self._canvas.group_elements(self._element_ids, self._group_id)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销取消分组命令失败: {e}")
            return False

