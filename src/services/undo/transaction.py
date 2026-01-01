"""
事务支持
Transaction Support

支持事务性操作
"""

from typing import Optional, List
from .command import Command, CompositeCommand
from .undo_manager import UndoManager

from src.utils.logger import get_logger

logger = get_logger(__name__)


class Transaction:
    """事务"""
    
    def __init__(self, undo_manager: UndoManager, description: str = "事务"):
        """
        初始化事务
        
        Args:
            undo_manager: 撤销管理器
            description: 事务描述
        """
        self._undo_manager = undo_manager
        self._description = description
        self._commands: List[Command] = []
        self._committed = False
        self._rolled_back = False
    
    def add_command(self, command: Command) -> None:
        """
        添加命令到事务
        
        Args:
            command: 命令对象
        """
        if self._committed or self._rolled_back:
            logger.warning("事务已提交或回滚，无法添加命令")
            return
        
        self._commands.append(command)
    
    def execute(self) -> bool:
        """
        执行事务中的所有命令
        
        Returns:
            是否成功
        """
        if self._committed or self._rolled_back:
            return False
        
        # 执行所有命令
        executed_commands = []
        for command in self._commands:
            if command.execute():
                executed_commands.append(command)
            else:
                # 如果某个命令失败，回滚已执行的命令
                for cmd in reversed(executed_commands):
                    cmd.undo()
                return False
        
        return True
    
    def commit(self) -> bool:
        """
        提交事务（作为单个撤销步骤）
        
        Returns:
            是否成功
        """
        if self._committed:
            return True
        
        if self._rolled_back:
            logger.warning("事务已回滚，无法提交")
            return False
        
        # 执行所有命令
        if not self.execute():
            return False
        
        # 创建复合命令
        composite = CompositeCommand(self._description, self._commands.copy())
        
        # 通过撤销管理器执行（这样会记录到历史）
        success = self._undo_manager.execute_command(composite)
        
        if success:
            self._committed = True
            logger.debug(f"事务已提交: {self._description}")
        
        return success
    
    def rollback(self) -> bool:
        """
        回滚事务
        
        Returns:
            是否成功
        """
        if self._rolled_back:
            return True
        
        if self._committed:
            logger.warning("事务已提交，无法回滚")
            return False
        
        # 撤销所有已执行的命令
        success = True
        for command in reversed(self._commands):
            if command.is_executed():
                if not command.undo():
                    success = False
        
        if success:
            self._rolled_back = True
            logger.debug(f"事务已回滚: {self._description}")
        
        return success
    
    def is_committed(self) -> bool:
        """检查是否已提交"""
        return self._committed
    
    def is_rolled_back(self) -> bool:
        """检查是否已回滚"""
        return self._rolled_back
    
    def get_description(self) -> str:
        """获取事务描述"""
        return self._description


class TransactionManager:
    """事务管理器"""
    
    def __init__(self, undo_manager: UndoManager):
        """
        初始化事务管理器
        
        Args:
            undo_manager: 撤销管理器
        """
        self._undo_manager = undo_manager
        self._current_transaction: Optional[Transaction] = None
    
    def begin_transaction(self, description: str = "事务") -> Transaction:
        """
        开始事务
        
        Args:
            description: 事务描述
            
        Returns:
            事务对象
        """
        if self._current_transaction and not self._current_transaction.is_committed():
            logger.warning("存在未提交的事务，将创建新事务")
        
        self._current_transaction = Transaction(self._undo_manager, description)
        return self._current_transaction
    
    def get_current_transaction(self) -> Optional[Transaction]:
        """获取当前事务"""
        return self._current_transaction
    
    def commit_transaction(self) -> bool:
        """
        提交当前事务
        
        Returns:
            是否成功
        """
        if not self._current_transaction:
            logger.warning("没有活动的事务")
            return False
        
        success = self._current_transaction.commit()
        if success:
            self._current_transaction = None
        return success
    
    def rollback_transaction(self) -> bool:
        """
        回滚当前事务
        
        Returns:
            是否成功
        """
        if not self._current_transaction:
            logger.warning("没有活动的事务")
            return False
        
        success = self._current_transaction.rollback()
        if success:
            self._current_transaction = None
        return success

