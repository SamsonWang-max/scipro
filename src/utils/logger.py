"""
日志配置模块
Logging configuration module

使用 loguru 提供高性能、易用的日志功能
"""

import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

from loguru import logger

# 日志目录
LOG_DIR = Path(__file__).parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 日志格式
LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
    "<level>{message}</level>"
)

LOG_FORMAT_FILE = (
    "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
    "{level: <8} | "
    "{name}:{function}:{line} | "
    "{message}"
)

# 是否已初始化
_initialized = False


def setup_logger(
    level: str = "DEBUG",
    log_file: Optional[str] = None,
    rotation: str = "10 MB",
    retention: str = "7 days",
    console_output: bool = True,
) -> None:
    """
    配置日志系统
    
    Args:
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件名，默认按日期生成
        rotation: 日志轮转大小
        retention: 日志保留时间
        console_output: 是否输出到控制台
    """
    global _initialized
    
    if _initialized:
        return
    
    # 移除默认处理器
    logger.remove()
    
    # 添加控制台输出
    # 在打包的应用中，sys.stderr 可能为 None（--noconsole 模式）
    if console_output and sys.stderr is not None:
        try:
            logger.add(
                sys.stderr,
                format=LOG_FORMAT,
                level=level,
                colorize=True,
                backtrace=True,
                diagnose=True,
            )
        except (TypeError, AttributeError):
            # 如果无法添加到 stderr，跳过控制台输出
            pass
    
    # 生成日志文件名
    if log_file is None:
        log_file = f"scivis_pro_{datetime.now().strftime('%Y%m%d')}.log"
    
    log_path = LOG_DIR / log_file
    
    # 添加文件输出
    logger.add(
        log_path,
        format=LOG_FORMAT_FILE,
        level=level,
        rotation=rotation,
        retention=retention,
        encoding="utf-8",
        backtrace=True,
        diagnose=True,
    )
    
    # 添加错误专用日志文件
    error_log_path = LOG_DIR / "errors.log"
    logger.add(
        error_log_path,
        format=LOG_FORMAT_FILE,
        level="ERROR",
        rotation="5 MB",
        retention="30 days",
        encoding="utf-8",
        backtrace=True,
        diagnose=True,
    )
    
    _initialized = True
    logger.info(f"日志系统初始化完成，日志文件: {log_path}")


def get_logger(name: str):
    """
    获取带有模块名称的日志记录器
    
    Args:
        name: 模块名称，通常使用 __name__
        
    Returns:
        配置好的 logger 实例
    """
    return logger.bind(name=name)


class LoggerMixin:
    """
    日志混入类，为类提供便捷的日志访问
    
    使用方法:
        class MyClass(LoggerMixin):
            def my_method(self):
                self.logger.info("Hello")
    """
    
    @property
    def logger(self):
        """获取类专属的 logger"""
        if not hasattr(self, "_logger"):
            self._logger = get_logger(self.__class__.__name__)
        return self._logger


# 提供便捷的日志函数
def debug(message: str, **kwargs) -> None:
    """记录调试信息"""
    logger.opt(depth=1).debug(message, **kwargs)


def info(message: str, **kwargs) -> None:
    """记录普通信息"""
    logger.opt(depth=1).info(message, **kwargs)


def warning(message: str, **kwargs) -> None:
    """记录警告信息"""
    logger.opt(depth=1).warning(message, **kwargs)


def error(message: str, **kwargs) -> None:
    """记录错误信息"""
    logger.opt(depth=1).error(message, **kwargs)


def critical(message: str, **kwargs) -> None:
    """记录严重错误"""
    logger.opt(depth=1).critical(message, **kwargs)


def exception(message: str, **kwargs) -> None:
    """记录异常信息（包含堆栈跟踪）"""
    logger.opt(depth=1).exception(message, **kwargs)

