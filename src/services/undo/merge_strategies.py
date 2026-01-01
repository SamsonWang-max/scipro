"""
命令合并策略
Merge Strategies

定义命令合并规则
"""

from typing import Optional
from datetime import datetime, timedelta
from .command import Command

from src.utils.logger import get_logger

logger = get_logger(__name__)


class MergeStrategy:
    """合并策略基类"""
    
    def can_merge(self, cmd1: Command, cmd2: Command) -> bool:
        """
        检查两个命令是否可以合并
        
        Args:
            cmd1: 第一个命令
            cmd2: 第二个命令
            
        Returns:
            是否可以合并
        """
        return False
    
    def merge(self, cmd1: Command, cmd2: Command) -> bool:
        """
        合并两个命令
        
        Args:
            cmd1: 第一个命令（将被修改）
            cmd2: 第二个命令
            
        Returns:
            是否成功合并
        """
        return False


class TimeWindowMergeStrategy(MergeStrategy):
    """时间窗口合并策略"""
    
    def __init__(self, time_window_seconds: float = 0.5):
        """
        初始化时间窗口合并策略
        
        Args:
            time_window_seconds: 时间窗口（秒）
        """
        self._time_window = timedelta(seconds=time_window_seconds)
    
    def can_merge(self, cmd1: Command, cmd2: Command) -> bool:
        """检查是否在时间窗口内"""
        time_diff = cmd2.get_timestamp() - cmd1.get_timestamp()
        return time_diff <= self._time_window and cmd1.can_merge(cmd2)
    
    def merge(self, cmd1: Command, cmd2: Command) -> bool:
        """合并命令"""
        if self.can_merge(cmd1, cmd2):
            return cmd1.merge(cmd2)
        return False


class SameTypeMergeStrategy(MergeStrategy):
    """相同类型合并策略"""
    
    def can_merge(self, cmd1: Command, cmd2: Command) -> bool:
        """检查是否是相同类型"""
        return (type(cmd1) == type(cmd2) and cmd1.can_merge(cmd2))
    
    def merge(self, cmd1: Command, cmd2: Command) -> bool:
        """合并命令"""
        if self.can_merge(cmd1, cmd2):
            return cmd1.merge(cmd2)
        return False


class ContinuousOperationMergeStrategy(MergeStrategy):
    """连续操作合并策略"""
    
    def __init__(self, max_merge_count: int = 10):
        """
        初始化连续操作合并策略
        
        Args:
            max_merge_count: 最大合并次数
        """
        self._max_merge_count = max_merge_count
        self._merge_counts: dict = {}  # {command_id: count}
    
    def can_merge(self, cmd1: Command, cmd2: Command) -> bool:
        """检查是否可以合并"""
        if not cmd1.can_merge(cmd2):
            return False
        
        # 检查合并次数
        cmd_id = id(cmd1)
        merge_count = self._merge_counts.get(cmd_id, 0)
        return merge_count < self._max_merge_count
    
    def merge(self, cmd1: Command, cmd2: Command) -> bool:
        """合并命令"""
        if self.can_merge(cmd1, cmd2):
            if cmd1.merge(cmd2):
                cmd_id = id(cmd1)
                self._merge_counts[cmd_id] = self._merge_counts.get(cmd_id, 0) + 1
                return True
        return False
    
    def reset_merge_count(self, cmd: Command) -> None:
        """重置合并计数"""
        cmd_id = id(cmd)
        if cmd_id in self._merge_counts:
            del self._merge_counts[cmd_id]


class MergeStrategyManager:
    """合并策略管理器"""
    
    def __init__(self):
        """初始化合并策略管理器"""
        self._strategies: list[MergeStrategy] = []
        
        # 添加默认策略
        self.add_strategy(TimeWindowMergeStrategy(0.5))
        self.add_strategy(SameTypeMergeStrategy())
    
    def add_strategy(self, strategy: MergeStrategy) -> None:
        """
        添加合并策略
        
        Args:
            strategy: 合并策略
        """
        self._strategies.append(strategy)
    
    def can_merge(self, cmd1: Command, cmd2: Command) -> bool:
        """
        检查是否可以合并
        
        Args:
            cmd1: 第一个命令
            cmd2: 第二个命令
            
        Returns:
            是否可以合并
        """
        for strategy in self._strategies:
            if strategy.can_merge(cmd1, cmd2):
                return True
        return False
    
    def merge(self, cmd1: Command, cmd2: Command) -> bool:
        """
        尝试合并命令
        
        Args:
            cmd1: 第一个命令（将被修改）
            cmd2: 第二个命令
            
        Returns:
            是否成功合并
        """
        for strategy in self._strategies:
            if strategy.can_merge(cmd1, cmd2):
                if strategy.merge(cmd1, cmd2):
                    return True
        return False

