"""
日志系统
Logger System

基于 Python logging 的多输出日志系统
"""

import logging
import sys
from logging.handlers import RotatingFileHandler, QueueHandler, QueueListener
import queue
from pathlib import Path
from typing import Optional, List
from PyQt6.QtCore import QObject, pyqtSignal

from .log_config import LogConfig

from src.utils.logger import get_logger as _get_utils_logger

logger = _get_utils_logger(__name__)


class UIHandler(logging.Handler):
    """UI 日志处理器"""
    
    def __init__(self, ui_signal=None):
        """初始化 UI 处理器"""
        super().__init__()
        self._ui_signal = ui_signal
    
    def set_signal(self, signal):
        """设置信号"""
        self._ui_signal = signal
    
    def emit(self, record: logging.LogRecord) -> None:
        """发送日志到 UI"""
        try:
            if self._ui_signal:
                message = self.format(record)
                self._ui_signal.emit({
                    "level": record.levelname,
                    "module": record.name,
                    "message": message,
                    "time": record.created,
                })
        except Exception:
            self.handleError(record)


class LoggingSystem(QObject):
    """日志系统"""
    
    # 信号：日志消息
    log_message = pyqtSignal(dict)  # {level, module, message, time}
    
    def __init__(self, config: Optional[LogConfig] = None):
        """初始化日志系统"""
        super().__init__()
        
        self._config = config or LogConfig()
        self._config.ensure_log_dir()
        
        self._queue: Optional[queue.Queue] = None
        self._listener: Optional[QueueListener] = None
        self._handlers: List[logging.Handler] = []
        
        self._setup_logging()
    
    def _setup_logging(self) -> None:
        """设置日志系统"""
        # 创建队列用于异步日志
        self._queue = queue.Queue(-1)  # 无限制队列
        
        # 获取根 logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, self._config.log_level))
        
        # 创建处理器
        handlers = []
        
        # 控制台处理器
        if self._config.console_enabled:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, self._config.console_level))
            console_handler.setFormatter(self._create_formatter())
            handlers.append(console_handler)
        
        # 文件处理器
        if self._config.log_file_enabled:
            file_handler = RotatingFileHandler(
                self._config.log_file_path,
                maxBytes=self._config.max_file_size_mb * 1024 * 1024,
                backupCount=self._config.backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(getattr(logging, self._config.log_level))
            file_handler.setFormatter(self._create_formatter())
            handlers.append(file_handler)
        
        # UI 处理器
        if self._config.ui_panel_enabled:
            ui_handler = UIHandler(self.log_message)
            ui_handler.setLevel(getattr(logging, self._config.ui_panel_level))
            ui_handler.setFormatter(self._create_formatter())
            handlers.append(ui_handler)
        
        # 创建队列处理器
        queue_handler = QueueHandler(self._queue)
        root_logger.addHandler(queue_handler)
        
        # 创建队列监听器
        self._listener = QueueListener(self._queue, *handlers, respect_handler_level=True)
        self._listener.start()
        
        self._handlers = handlers
        
        logger.info("日志系统已初始化")
    
    def _create_formatter(self) -> logging.Formatter:
        """创建日志格式器"""
        fmt = '%(asctime)s [%(levelname)8s] %(name)s: %(message)s'
        datefmt = '%Y-%m-%d %H:%M:%S'
        return logging.Formatter(fmt, datefmt)
    
    def shutdown(self) -> None:
        """关闭日志系统"""
        if self._listener:
            self._listener.stop()
        
        for handler in self._handlers:
            handler.close()
    
    def get_config(self) -> LogConfig:
        """获取配置"""
        return self._config
    
    def set_level(self, level: str) -> None:
        """
        设置日志级别
        
        Args:
            level: 日志级别
        """
        self._config.log_level = level
        logging.getLogger().setLevel(getattr(logging, level))


# 全局日志系统实例
_logging_system: Optional[LoggingSystem] = None


def setup_logging(config: Optional[LogConfig] = None) -> LoggingSystem:
    """
    设置日志系统
    
    Args:
        config: 日志配置
        
    Returns:
        日志系统实例
    """
    global _logging_system
    
    if _logging_system is None:
        _logging_system = LoggingSystem(config)
    else:
        _logging_system.shutdown()
        _logging_system = LoggingSystem(config)
    
    return _logging_system


def get_logger(name: str) -> logging.Logger:
    """
    获取 logger
    
    Args:
        name: logger 名称（通常是 __name__）
        
    Returns:
        Logger 实例
    """
    return logging.getLogger(name)


def get_logging_system() -> Optional[LoggingSystem]:
    """获取日志系统实例"""
    return _logging_system

