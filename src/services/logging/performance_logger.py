"""
性能日志
Performance Logger

操作耗时和内存使用记录
"""

import time
import functools
import os

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    psutil = None
from typing import Dict, Any, Optional, Callable
from datetime import datetime
from contextlib import contextmanager
from collections import defaultdict

from .logger import get_logger

logger = get_logger(__name__)


class PerformanceLogger:
    """性能日志记录器"""
    
    def __init__(self):
        """初始化性能日志记录器"""
        self._operation_times: Dict[str, list] = defaultdict(list)
        self._memory_snapshots: list = []
        self._enabled = True
    
    def enable(self) -> None:
        """启用性能日志"""
        self._enabled = True
    
    def disable(self) -> None:
        """禁用性能日志"""
        self._enabled = False
    
    @contextmanager
    def measure_operation(self, operation_name: str):
        """
        测量操作耗时
        
        Args:
            operation_name: 操作名称
            
        Yields:
            上下文管理器
        """
        if not self._enabled:
            yield
            return
        
        start_time = time.perf_counter()
        start_memory = self._get_memory_usage()
        
        try:
            yield
        finally:
            end_time = time.perf_counter()
            end_memory = self._get_memory_usage()
            
            duration = end_time - start_time
            memory_delta = end_memory - start_memory
            
            self._record_operation(operation_name, duration, memory_delta)
    
    def _record_operation(self, operation_name: str, duration: float, memory_delta: int) -> None:
        """
        记录操作
        
        Args:
            operation_name: 操作名称
            duration: 耗时（秒）
            memory_delta: 内存变化（字节）
        """
        self._operation_times[operation_name].append({
            "duration": duration,
            "memory_delta": memory_delta,
            "timestamp": datetime.now().isoformat(),
        })
        
        # 如果操作较慢，记录警告
        if duration > 1.0:
            logger.warning(
                f"操作 '{operation_name}' 耗时 {duration:.2f}s, "
                f"内存变化: {memory_delta / 1024 / 1024:.2f} MB"
            )
    
    def measure_function(self, operation_name: Optional[str] = None):
        """
        函数性能测量装饰器
        
        Args:
            operation_name: 操作名称（None 表示使用函数名）
        """
        def decorator(func: Callable):
            name = operation_name or f"{func.__module__}.{func.__name__}"
            
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                with self.measure_operation(name):
                    return func(*args, **kwargs)
            return wrapper
        return decorator
    
    def _get_memory_usage(self) -> int:
        """
        获取当前内存使用
        
        Returns:
            内存使用（字节）
        """
        if not PSUTIL_AVAILABLE:
            return 0
        
        try:
            process = psutil.Process(os.getpid())
            return process.memory_info().rss
        except Exception:
            return 0
    
    def take_memory_snapshot(self, label: str = "") -> None:
        """
        拍摄内存快照
        
        Args:
            label: 快照标签
        """
        if not self._enabled:
            return
        
        memory = self._get_memory_usage()
        self._memory_snapshots.append({
            "memory": memory,
            "label": label,
            "timestamp": datetime.now().isoformat(),
        })
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        stats = {}
        
        # 操作统计
        for operation_name, times in self._operation_times.items():
            durations = [t["duration"] for t in times]
            stats[operation_name] = {
                "count": len(times),
                "total_time": sum(durations),
                "average_time": sum(durations) / len(durations) if durations else 0,
                "min_time": min(durations) if durations else 0,
                "max_time": max(durations) if durations else 0,
            }
        
        # 内存统计
        if self._memory_snapshots:
            memories = [s["memory"] for s in self._memory_snapshots]
            stats["memory"] = {
                "snapshots": len(self._memory_snapshots),
                "current": memories[-1] if memories else 0,
                "peak": max(memories) if memories else 0,
                "average": sum(memories) / len(memories) if memories else 0,
            }
        
        return stats
    
    def identify_bottlenecks(self, threshold: float = 1.0) -> List[Dict[str, Any]]:
        """
        识别性能瓶颈
        
        Args:
            threshold: 耗时阈值（秒）
            
        Returns:
            瓶颈列表
        """
        bottlenecks = []
        
        for operation_name, times in self._operation_times.items():
            avg_time = sum(t["duration"] for t in times) / len(times) if times else 0
            max_time = max(t["duration"] for t in times) if times else 0
            
            if avg_time > threshold or max_time > threshold * 2:
                bottlenecks.append({
                    "operation": operation_name,
                    "average_time": avg_time,
                    "max_time": max_time,
                    "count": len(times),
                })
        
        # 按平均耗时排序
        bottlenecks.sort(key=lambda x: x["average_time"], reverse=True)
        
        return bottlenecks
    
    def generate_report(self) -> str:
        """
        生成性能报告
        
        Returns:
            报告文本
        """
        stats = self.get_statistics()
        bottlenecks = self.identify_bottlenecks()
        
        report_lines = ["=" * 60, "性能报告", "=" * 60, ""]
        
        # 操作统计
        report_lines.append("操作统计:")
        report_lines.append("-" * 60)
        for operation, stat in sorted(stats.items()):
            if operation != "memory":
                report_lines.append(
                    f"  {operation}:"
                    f"  调用次数: {stat['count']}, "
                    f"  总耗时: {stat['total_time']:.2f}s, "
                    f"  平均耗时: {stat['average_time']:.2f}s, "
                    f"  最大耗时: {stat['max_time']:.2f}s"
                )
        
        # 内存统计
        if "memory" in stats:
            mem_stat = stats["memory"]
            report_lines.append("\n内存统计:")
            report_lines.append("-" * 60)
            report_lines.append(
                f"  快照数: {mem_stat['snapshots']}, "
                f"  当前: {mem_stat['current'] / 1024 / 1024:.2f} MB, "
                f"  峰值: {mem_stat['peak'] / 1024 / 1024:.2f} MB, "
                f"  平均: {mem_stat['average'] / 1024 / 1024:.2f} MB"
            )
        
        # 性能瓶颈
        if bottlenecks:
            report_lines.append("\n性能瓶颈:")
            report_lines.append("-" * 60)
            for bottleneck in bottlenecks:
                report_lines.append(
                    f"  {bottleneck['operation']}: "
                    f"平均 {bottleneck['average_time']:.2f}s, "
                    f"最大 {bottleneck['max_time']:.2f}s "
                    f"({bottleneck['count']} 次调用)"
                )
        
        return "\n".join(report_lines)
    
    def clear_statistics(self) -> None:
        """清空统计"""
        self._operation_times.clear()
        self._memory_snapshots.clear()


# 全局性能日志记录器
_performance_logger: Optional[PerformanceLogger] = None


def get_performance_logger() -> PerformanceLogger:
    """获取性能日志记录器"""
    global _performance_logger
    if _performance_logger is None:
        _performance_logger = PerformanceLogger()
    return _performance_logger

