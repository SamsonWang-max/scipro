"""
命令历史
Command History

管理撤销和重做栈
"""

from typing import List, Optional
from .command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class CommandHistory:
    """命令历史"""
    
    def __init__(self, max_size: int = 50):
        """
        初始化命令历史
        
        Args:
            max_size: 最大历史步数
        """
        self._max_size = max_size
        self._undo_stack: List[Command] = []
        self._redo_stack: List[Command] = []
        self._save_point_index: int = -1  # 保存点位置
    
    def push(self, command: Command) -> None:
        """
        压入命令到撤销栈
        
        Args:
            command: 命令对象
        """
        # 清空重做栈
        self._redo_stack.clear()
        
        # 检查是否可以与上一个命令合并
        if self._undo_stack and self._undo_stack[-1].can_merge(command):
            if self._undo_stack[-1].merge(command):
                logger.debug(f"命令已合并: {command.get_description()}")
                return
        
        # 添加到撤销栈
        self._undo_stack.append(command)
        
        # 限制栈大小
        if len(self._undo_stack) > self._max_size:
            # 移除最旧的命令
            removed = self._undo_stack.pop(0)
            # 如果保存点在移除的命令之前，更新保存点
            if self._save_point_index >= 0:
                self._save_point_index -= 1
        
        # 更新保存点索引
        if self._save_point_index >= len(self._undo_stack):
            self._save_point_index = -1  # 保存点已失效
    
    def undo(self) -> Optional[Command]:
        """
        撤销上一步
        
        Returns:
            被撤销的命令（如果没有可撤销的命令返回 None）
        """
        if not self._undo_stack:
            return None
        
        command = self._undo_stack.pop()
        if command.undo():
            self._redo_stack.append(command)
            logger.debug(f"已撤销: {command.get_description()}")
            return command
        else:
            # 撤销失败，放回栈中
            self._undo_stack.append(command)
            return None
    
    def redo(self) -> Optional[Command]:
        """
        重做
        
        Returns:
            被重做的命令（如果没有可重做的命令返回 None）
        """
        if not self._redo_stack:
            return None
        
        command = self._redo_stack.pop()
        if command.redo():
            self._undo_stack.append(command)
            logger.debug(f"已重做: {command.get_description()}")
            return command
        else:
            # 重做失败，放回栈中
            self._redo_stack.append(command)
            return None
    
    def can_undo(self) -> bool:
        """检查是否可以撤销"""
        return len(self._undo_stack) > 0
    
    def can_redo(self) -> bool:
        """检查是否可以重做"""
        return len(self._redo_stack) > 0
    
    def get_undo_description(self) -> Optional[str]:
        """
        获取撤销操作描述
        
        Returns:
            命令描述
        """
        if self._undo_stack:
            return self._undo_stack[-1].get_description()
        return None
    
    def get_redo_description(self) -> Optional[str]:
        """
        获取重做操作描述
        
        Returns:
            命令描述
        """
        if self._redo_stack:
            return self._redo_stack[-1].get_description()
        return None
    
    def set_save_point(self) -> None:
        """设置保存点"""
        self._save_point_index = len(self._undo_stack) - 1
        logger.debug(f"保存点已设置: {self._save_point_index}")
    
    def is_at_save_point(self) -> bool:
        """
        检查是否在保存点
        
        Returns:
            是否在保存点
        """
        return self._save_point_index == len(self._undo_stack) - 1
    
    def clear(self) -> None:
        """清空历史"""
        self._undo_stack.clear()
        self._redo_stack.clear()
        self._save_point_index = -1
        logger.debug("命令历史已清空")
    
    def get_history(self) -> dict:
        """
        获取历史信息
        
        Returns:
            历史信息字典
        """
        return {
            "undo_count": len(self._undo_stack),
            "redo_count": len(self._redo_stack),
            "save_point_index": self._save_point_index,
            "is_at_save_point": self.is_at_save_point(),
        }
    
    def get_undo_stack(self) -> List[Command]:
        """获取撤销栈（只读）"""
        return self._undo_stack.copy()
    
    def get_redo_stack(self) -> List[Command]:
        """获取重做栈（只读）"""
        return self._redo_stack.copy()
    
    def set_max_size(self, max_size: int) -> None:
        """
        设置最大历史步数
        
        Args:
            max_size: 最大步数
        """
        self._max_size = max_size
        
        # 如果当前栈超过限制，移除最旧的命令
        while len(self._undo_stack) > max_size:
            self._undo_stack.pop(0)
            if self._save_point_index >= 0:
                self._save_point_index -= 1

