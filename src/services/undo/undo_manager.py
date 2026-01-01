"""
撤销管理器
Undo Manager

管理撤销和重做操作
"""

from typing import Optional
from PyQt6.QtCore import QObject, pyqtSignal

from .command import Command
from .command_history import CommandHistory

from src.utils.logger import get_logger

logger = get_logger(__name__)


class UndoManager(QObject):
    """撤销管理器"""
    
    # 信号
    history_changed = pyqtSignal()  # 历史改变
    save_point_changed = pyqtSignal(bool)  # 保存点状态改变
    
    def __init__(self, max_history: int = 50, parent=None):
        """
        初始化撤销管理器
        
        Args:
            max_history: 最大历史步数
            parent: 父对象
        """
        super().__init__(parent)
        
        self._history = CommandHistory(max_history)
        self._is_executing = False  # 防止递归执行
    
    def execute_command(self, command: Command) -> bool:
        """
        执行并记录命令
        
        Args:
            command: 命令对象
            
        Returns:
            是否成功
        """
        if self._is_executing:
            logger.warning("命令执行中，忽略新命令")
            return False
        
        self._is_executing = True
        try:
            # 执行命令
            if command.execute():
                # 记录到历史
                self._history.push(command)
                
                # 通知历史改变
                self.history_changed.emit()
                
                # 检查保存点状态
                self._check_save_point()
                
                logger.debug(f"命令已执行: {command.get_description()}")
                return True
            else:
                logger.warning(f"命令执行失败: {command.get_description()}")
                return False
        finally:
            self._is_executing = False
    
    def undo(self) -> bool:
        """
        撤销上一步
        
        Returns:
            是否成功
        """
        if self._is_executing:
            return False
        
        self._is_executing = True
        try:
            command = self._history.undo()
            if command:
                self.history_changed.emit()
                self._check_save_point()
                return True
            return False
        finally:
            self._is_executing = False
    
    def redo(self) -> bool:
        """
        重做
        
        Returns:
            是否成功
        """
        if self._is_executing:
            return False
        
        self._is_executing = True
        try:
            command = self._history.redo()
            if command:
                self.history_changed.emit()
                self._check_save_point()
                return True
            return False
        finally:
            self._is_executing = False
    
    def can_undo(self) -> bool:
        """检查是否可以撤销"""
        return self._history.can_undo()
    
    def can_redo(self) -> bool:
        """检查是否可以重做"""
        return self._history.can_redo()
    
    def get_undo_description(self) -> Optional[str]:
        """获取撤销操作描述"""
        return self._history.get_undo_description()
    
    def get_redo_description(self) -> Optional[str]:
        """获取重做操作描述"""
        return self._history.get_redo_description()
    
    def set_save_point(self) -> None:
        """设置保存点"""
        self._history.set_save_point()
        self._check_save_point()
    
    def is_at_save_point(self) -> bool:
        """检查是否在保存点"""
        return self._history.is_at_save_point()
    
    def clear_history(self) -> None:
        """清空历史"""
        self._history.clear()
        self.history_changed.emit()
        self._check_save_point()
    
    def get_history(self) -> dict:
        """获取历史信息"""
        return self._history.get_history()
    
    def _check_save_point(self) -> None:
        """检查保存点状态并发送信号"""
        is_at_save_point = self._history.is_at_save_point()
        self.save_point_changed.emit(is_at_save_point)
    
    def set_max_history(self, max_history: int) -> None:
        """
        设置最大历史步数
        
        Args:
            max_history: 最大步数
        """
        self._history.set_max_size(max_history)

