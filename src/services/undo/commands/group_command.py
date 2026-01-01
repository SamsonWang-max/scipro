"""分组命令"""
from typing import Any, List
from ..command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class GroupCommand(Command):
    """分组命令"""
    
    def __init__(
        self,
        canvas: Any,
        element_ids: List[str],
        group_id: Optional[str] = None,
        description: str = "分组"
    ):
        """
        初始化命令
        
        Args:
            canvas: 画布对象
            element_ids: 元素 ID 列表
            group_id: 分组 ID（None 表示自动生成）
            description: 命令描述
        """
        super().__init__(description)
        self._canvas = canvas
        self._element_ids = element_ids.copy()
        self._group_id = group_id
    
    def execute(self) -> bool:
        """执行命令"""
        try:
            if self._canvas:
                # TODO: 调用画布分组
                # self._group_id = self._canvas.group_elements(self._element_ids)
                pass
            self._mark_executed()
            return True
        except Exception as e:
            logger.error(f"执行分组命令失败: {e}")
            return False
    
    def undo(self) -> bool:
        """撤销命令"""
        try:
            if self._canvas and self._group_id:
                # TODO: 取消分组
                # self._canvas.ungroup(self._group_id)
                pass
            self._mark_undone()
            return True
        except Exception as e:
            logger.error(f"撤销分组命令失败: {e}")
            return False
    
    def get_group_id(self) -> Optional[str]:
        """获取分组 ID"""
        return self._group_id

