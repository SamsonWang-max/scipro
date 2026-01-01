"""
错误处理器
Error Handler

全局异常捕获和错误处理
"""

import sys
import traceback
from typing import Optional, Dict, Any, Callable
from enum import Enum
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QApplication

from .logger import get_logger

logger = get_logger(__name__)


class ErrorType(Enum):
    """错误类型"""
    USER_ERROR = "user_error"      # 用户错误（输入错误等）
    SYSTEM_ERROR = "system_error"   # 系统错误（资源不足等）
    DATA_ERROR = "data_error"       # 数据错误（格式错误等）
    NETWORK_ERROR = "network_error" # 网络错误
    PERMISSION_ERROR = "permission_error"  # 权限错误
    UNKNOWN_ERROR = "unknown_error" # 未知错误


class ErrorHandler(QObject):
    """错误处理器"""
    
    # 信号
    error_occurred = pyqtSignal(dict)  # 错误信息字典
    
    def __init__(self, parent=None):
        """初始化错误处理器"""
        super().__init__(parent)
        
        self._handlers: Dict[ErrorType, List[Callable]] = {}
        self._recovery_strategies: Dict[str, Callable] = {}
        
        # 安装全局异常处理器
        sys.excepthook = self._global_exception_handler
        
        # 安装 Qt 异常处理器
        if QApplication.instance():
            QApplication.instance().installEventFilter(self)
    
    def _global_exception_handler(self, exc_type, exc_value, exc_traceback):
        """全局异常处理器"""
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        error_info = self._classify_error(exc_type, exc_value, exc_traceback)
        self.handle_error(error_info)
    
    def _classify_error(
        self,
        exc_type: type,
        exc_value: Exception,
        exc_traceback
    ) -> Dict[str, Any]:
        """
        分类错误
        
        Args:
            exc_type: 异常类型
            exc_value: 异常值
            exc_traceback: 追踪信息
            
        Returns:
            错误信息字典
        """
        error_type = ErrorType.UNKNOWN_ERROR
        friendly_message = str(exc_value)
        
        # 分类错误
        error_name = exc_type.__name__
        
        if error_name in ['ValueError', 'TypeError', 'KeyError', 'IndexError']:
            error_type = ErrorType.USER_ERROR
            friendly_message = self._get_user_friendly_message(exc_value)
        elif error_name in ['FileNotFoundError', 'PermissionError', 'OSError']:
            error_type = ErrorType.SYSTEM_ERROR
            friendly_message = f"文件操作错误: {exc_value}"
        elif error_name in ['IOError', 'UnicodeDecodeError']:
            error_type = ErrorType.DATA_ERROR
            friendly_message = f"数据格式错误: {exc_value}"
        elif error_name in ['ConnectionError', 'TimeoutError']:
            error_type = ErrorType.NETWORK_ERROR
            friendly_message = f"网络连接错误: {exc_value}"
        elif error_name == 'PermissionError':
            error_type = ErrorType.PERMISSION_ERROR
            friendly_message = f"权限不足: {exc_value}"
        
        # 生成错误信息
        error_info = {
            "type": error_type,
            "exception_type": error_name,
            "message": str(exc_value),
            "friendly_message": friendly_message,
            "traceback": ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback)),
            "module": exc_traceback.tb_frame.f_code.co_filename if exc_traceback else None,
            "line": exc_traceback.tb_lineno if exc_traceback else None,
        }
        
        return error_info
    
    def _get_user_friendly_message(self, exception: Exception) -> str:
        """获取用户友好的错误消息"""
        error_name = type(exception).__name__
        
        messages = {
            'ValueError': '输入值无效，请检查输入内容',
            'TypeError': '类型错误，请检查数据类型',
            'KeyError': '缺少必需的参数或键',
            'IndexError': '索引超出范围',
            'FileNotFoundError': '文件不存在，请检查文件路径',
            'PermissionError': '没有访问权限，请检查文件权限',
        }
        
        return messages.get(error_name, str(exception))
    
    def handle_error(self, error_info: Dict[str, Any]) -> None:
        """
        处理错误
        
        Args:
            error_info: 错误信息字典
        """
        # 记录日志
        logger.error(
            f"[{error_info['type'].value}] {error_info['message']}\n"
            f"{error_info['traceback']}"
        )
        
        # 触发信号
        self.error_occurred.emit(error_info)
        
        # 调用注册的处理器
        error_type = error_info['type']
        if error_type in self._handlers:
            for handler in self._handlers[error_type]:
                try:
                    handler(error_info)
                except Exception as e:
                    logger.error(f"错误处理器执行失败: {e}")
        
        # 尝试恢复
        recovery_key = f"{error_info['exception_type']}_{error_info.get('module', '')}"
        if recovery_key in self._recovery_strategies:
            try:
                self._recovery_strategies[recovery_key](error_info)
            except Exception as e:
                logger.error(f"错误恢复策略执行失败: {e}")
    
    def register_error_handler(self, error_type: ErrorType, handler: Callable) -> None:
        """
        注册错误处理器
        
        Args:
            error_type: 错误类型
            handler: 处理函数
        """
        if error_type not in self._handlers:
            self._handlers[error_type] = []
        self._handlers[error_type].append(handler)
    
    def register_recovery_strategy(self, error_key: str, strategy: Callable) -> None:
        """
        注册恢复策略
        
        Args:
            error_key: 错误键（格式：ExceptionType_module）
            strategy: 恢复函数
        """
        self._recovery_strategies[error_key] = strategy
    
    def handle_user_error(self, message: str, exception: Optional[Exception] = None) -> None:
        """
        处理用户错误
        
        Args:
            message: 错误消息
            exception: 异常对象
        """
        error_info = {
            "type": ErrorType.USER_ERROR,
            "exception_type": type(exception).__name__ if exception else "UserError",
            "message": message,
            "friendly_message": message,
            "traceback": traceback.format_exc() if exception else None,
        }
        self.handle_error(error_info)
    
    def handle_system_error(self, message: str, exception: Optional[Exception] = None) -> None:
        """
        处理系统错误
        
        Args:
            message: 错误消息
            exception: 异常对象
        """
        error_info = {
            "type": ErrorType.SYSTEM_ERROR,
            "exception_type": type(exception).__name__ if exception else "SystemError",
            "message": message,
            "friendly_message": message,
            "traceback": traceback.format_exc() if exception else None,
        }
        self.handle_error(error_info)

