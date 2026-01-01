"""
历史管理器
History Manager

实现撤销/重做功能
"""

from typing import Optional, List, Any
from abc import ABC, abstractmethod
from PyQt6.QtCore import pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class Command(ABC):
    """命令接口（命令模式）"""
    
    @abstractmethod
    def execute(self) -> None:
        """执行命令"""
        pass
    
    @abstractmethod
    def undo(self) -> None:
        """撤销命令"""
        pass
    
    @abstractmethod
    def merge_with(self, other: 'Command') -> bool:
        """
        尝试与另一个命令合并
        
        Args:
            other: 另一个命令
            
        Returns:
            是否成功合并
        """
        return False


class HistoryManager:
    """历史管理器"""
    
    # 信号
    history_changed = pyqtSignal()  # 历史状态改变
    can_undo_changed = pyqtSignal(bool)
    can_redo_changed = pyqtSignal(bool)
    
    def __init__(self, max_history: int = 100):
        """
        初始化历史管理器
        
        Args:
            max_history: 最大历史记录数
        """
        self._undo_stack: List[Command] = []
        self._redo_stack: List[Command] = []
        self._max_history = max_history
        self._current_batch: Optional[List[Command]] = None
    
    # ==================== 执行命令 ====================
    
    def execute(self, command: Command) -> None:
        """
        执行命令
        
        Args:
            command: 命令对象
        """
        # 清空重做栈
        self._redo_stack.clear()
        self.can_redo_changed.emit(False)
        
        # 尝试与上一个命令合并
        if self._undo_stack and self._undo_stack[-1].merge_with(command):
            return
        
        # 执行命令
        command.execute()
        
        # 添加到撤销栈
        self._undo_stack.append(command)
        
        # 限制历史记录数量
        if len(self._undo_stack) > self._max_history:
            self._undo_stack.pop(0)
        
        self.can_undo_changed.emit(True)
        self.history_changed.emit()
    
    def start_batch(self) -> None:
        """开始批处理（多个命令作为一个操作）"""
        self._current_batch = []
    
    def add_to_batch(self, command: Command) -> None:
        """添加到批处理"""
        if self._current_batch is not None:
            self._current_batch.append(command)
    
    def end_batch(self) -> None:
        """结束批处理"""
        if self._current_batch and len(self._current_batch) > 0:
            # 创建一个组合命令
            batch_command = BatchCommand(self._current_batch)
            self.execute(batch_command)
        
        self._current_batch = None
    
    # ==================== 撤销/重做 ====================
    
    def undo(self) -> bool:
        """
        撤销
        
        Returns:
            是否成功撤销
        """
        if not self.can_undo():
            return False
        
        command = self._undo_stack.pop()
        command.undo()
        
        self._redo_stack.append(command)
        
        self.can_undo_changed.emit(self.can_undo())
        self.can_redo_changed.emit(True)
        self.history_changed.emit()
        
        return True
    
    def redo(self) -> bool:
        """
        重做
        
        Returns:
            是否成功重做
        """
        if not self.can_redo():
            return False
        
        command = self._redo_stack.pop()
        command.execute()
        
        self._undo_stack.append(command)
        
        self.can_undo_changed.emit(True)
        self.can_redo_changed.emit(self.can_redo())
        self.history_changed.emit()
        
        return True
    
    # ==================== 查询 ====================
    
    def can_undo(self) -> bool:
        """是否可以撤销"""
        return len(self._undo_stack) > 0
    
    def can_redo(self) -> bool:
        """是否可以重做"""
        return len(self._redo_stack) > 0
    
    def get_undo_text(self) -> Optional[str]:
        """获取撤销操作描述"""
        if self._undo_stack:
            return str(self._undo_stack[-1])
        return None
    
    def get_redo_text(self) -> Optional[str]:
        """获取重做操作描述"""
        if self._redo_stack:
            return str(self._redo_stack[-1])
        return None
    
    def clear(self) -> None:
        """清除所有历史"""
        self._undo_stack.clear()
        self._redo_stack.clear()
        self.can_undo_changed.emit(False)
        self.can_redo_changed.emit(False)
        self.history_changed.emit()


class BatchCommand(Command):
    """批处理命令"""
    
    def __init__(self, commands: List[Command]):
        """初始化批处理命令"""
        self._commands = commands
    
    def execute(self) -> None:
        """执行所有命令"""
        for cmd in self._commands:
            cmd.execute()
    
    def undo(self) -> None:
        """撤销所有命令（逆序）"""
        for cmd in reversed(self._commands):
            cmd.undo()
    
    def merge_with(self, other: Command) -> bool:
        """批处理命令不合并"""
        return False
    
    def __str__(self) -> str:
        return f"批处理操作 ({len(self._commands)} 个命令)"


# 常用命令实现

class AddItemCommand(Command):
    """添加项命令"""
    
    def __init__(self, scene, item, parent=None):
        """初始化"""
        self._scene = scene
        self._item = item
        self._parent = parent
    
    def execute(self) -> None:
        """执行"""
        self._scene.addItem(self._item)
        if self._parent:
            self._item.setParentItem(self._parent)
    
    def undo(self) -> None:
        """撤销"""
        self._scene.removeItem(self._item)
    
    def merge_with(self, other: Command) -> bool:
        return False
    
    def __str__(self) -> str:
        return "添加项"


class RemoveItemCommand(Command):
    """删除项命令"""
    
    def __init__(self, scene, item):
        """初始化"""
        self._scene = scene
        self._item = item
        self._parent = item.parentItem()
        self._pos = item.pos()
        self._z_value = item.zValue()
    
    def execute(self) -> None:
        """执行"""
        self._scene.removeItem(self._item)
    
    def undo(self) -> None:
        """撤销"""
        self._scene.addItem(self._item)
        if self._parent:
            self._item.setParentItem(self._parent)
        self._item.setPos(self._pos)
        self._item.setZValue(self._z_value)
    
    def merge_with(self, other: Command) -> bool:
        return False
    
    def __str__(self) -> str:
        return "删除项"


class MoveItemCommand(Command):
    """移动项命令"""
    
    def __init__(self, item, old_pos, new_pos):
        """初始化"""
        self._item = item
        self._old_pos = old_pos
        self._new_pos = new_pos
        self._merge_count = 0
    
    def execute(self) -> None:
        """执行"""
        self._item.setPos(self._new_pos)
    
    def undo(self) -> None:
        """撤销"""
        self._item.setPos(self._old_pos)
    
    def merge_with(self, other: Command) -> bool:
        """合并连续的移动操作"""
        if isinstance(other, MoveItemCommand) and other._item == self._item:
            self._new_pos = other._new_pos
            self._merge_count += 1
            return True
        return False
    
    def __str__(self) -> str:
        return "移动项"

