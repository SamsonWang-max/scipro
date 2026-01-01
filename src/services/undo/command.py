"""
命令基类
Command Base

定义命令接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Any
from datetime import datetime

from src.utils.logger import get_logger

logger = get_logger(__name__)


class Command(ABC):
    """命令抽象基类"""
    
    def __init__(self, description: str = ""):
        """
        初始化命令
        
        Args:
            description: 命令描述
        """
        self._description = description
        self._timestamp = datetime.now()
        self._executed = False
    
    @abstractmethod
    def execute(self) -> bool:
        """
        执行命令
        
        Returns:
            是否成功
        """
        pass
    
    @abstractmethod
    def undo(self) -> bool:
        """
        撤销命令
        
        Returns:
            是否成功
        """
        pass
    
    def redo(self) -> bool:
        """
        重做命令（默认调用 execute）
        
        Returns:
            是否成功
        """
        return self.execute()
    
    def can_merge(self, other: 'Command') -> bool:
        """
        检查是否可以与另一个命令合并
        
        Args:
            other: 另一个命令
            
        Returns:
            是否可以合并
        """
        return False
    
    def merge(self, other: 'Command') -> bool:
        """
        合并另一个命令
        
        Args:
            other: 另一个命令
            
        Returns:
            是否成功合并
        """
        return False
    
    def get_description(self) -> str:
        """
        获取命令描述
        
        Returns:
            命令描述
        """
        return self._description or self.__class__.__name__
    
    def get_timestamp(self) -> datetime:
        """获取时间戳"""
        return self._timestamp
    
    def is_executed(self) -> bool:
        """检查是否已执行"""
        return self._executed
    
    def _mark_executed(self) -> None:
        """标记为已执行"""
        self._executed = True
    
    def _mark_undone(self) -> None:
        """标记为已撤销"""
        self._executed = False


class CompositeCommand(Command):
    """复合命令（多个命令的组合）"""
    
    def __init__(self, description: str = "", commands: Optional[list] = None):
        """
        初始化复合命令
        
        Args:
            description: 命令描述
            commands: 命令列表
        """
        super().__init__(description)
        self._commands = commands or []
    
    def add_command(self, command: Command) -> None:
        """
        添加命令
        
        Args:
            command: 命令对象
        """
        self._commands.append(command)
    
    def execute(self) -> bool:
        """执行所有命令"""
        success = True
        for command in self._commands:
            if not command.execute():
                # 如果某个命令失败，回滚已执行的命令
                self._rollback()
                return False
        self._mark_executed()
        return True
    
    def undo(self) -> bool:
        """撤销所有命令（逆序）"""
        success = True
        for command in reversed(self._commands):
            if not command.undo():
                success = False
        self._mark_undone()
        return success
    
    def redo(self) -> bool:
        """重做所有命令"""
        return self.execute()
    
    def _rollback(self) -> None:
        """回滚已执行的命令"""
        for command in reversed(self._commands):
            if command.is_executed():
                command.undo()
    
    def get_commands(self) -> list:
        """获取命令列表"""
        return self._commands.copy()

