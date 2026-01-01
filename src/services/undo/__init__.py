"""
撤销/重做系统模块
Undo/Redo System Module

提供完整的撤销和重做功能
"""

from .command import Command, CompositeCommand
from .command_history import CommandHistory
from .undo_manager import UndoManager
from .transaction import Transaction, TransactionManager
from .merge_strategies import MergeStrategy, MergeStrategyManager
from .history_panel import HistoryPanel

__all__ = [
    "Command",
    "CompositeCommand",
    "CommandHistory",
    "UndoManager",
    "Transaction",
    "TransactionManager",
    "MergeStrategy",
    "MergeStrategyManager",
    "HistoryPanel",
]

