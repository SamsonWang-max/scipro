"""
脚本引擎
Script Engine

提供脚本执行环境和管理
"""

import sys
import io
import traceback
from typing import Any, Dict, Optional, Callable
from threading import Thread, Event
import queue
from PyQt6.QtCore import QObject, pyqtSignal, QThread

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ScriptEngine(QObject):
    """脚本引擎"""
    
    # 信号
    output_received = pyqtSignal(str)  # 输出文本
    error_occurred = pyqtSignal(str)   # 错误消息
    execution_finished = pyqtSignal(object)  # 执行结果
    execution_started = pyqtSignal()
    
    def __init__(self, parent=None):
        """初始化脚本引擎"""
        super().__init__(parent)
        
        self._globals: Dict[str, Any] = {}
        self._locals: Dict[str, Any] = {}
        self._execution_thread: Optional[QThread] = None
        self._stop_event = Event()
        
        # 初始化执行环境
        self._init_environment()
    
    def _init_environment(self) -> None:
        """初始化执行环境"""
        # 导入常用模块
        import numpy as np
        import pandas as pd
        import matplotlib.pyplot as plt
        
        # 基础环境
        self._globals.update({
            '__builtins__': __builtins__,
            'np': np,
            'pandas': pd,
            'pd': pd,
            'plt': plt,
            'matplotlib': plt,
        })
    
    def set_api(self, api_name: str, api_object: Any) -> None:
        """
        设置 API 对象
        
        Args:
            api_name: API 名称
            api_object: API 对象
        """
        self._globals[api_name] = api_object
    
    def set_variable(self, name: str, value: Any) -> None:
        """
        设置变量
        
        Args:
            name: 变量名
            value: 变量值
        """
        self._globals[name] = value
    
    def get_variable(self, name: str) -> Any:
        """
        获取变量
        
        Args:
            name: 变量名
            
        Returns:
            变量值
        """
        return self._globals.get(name)
    
    def execute(
        self,
        code: str,
        output_callback: Optional[Callable[[str], None]] = None,
        error_callback: Optional[Callable[[str], None]] = None
    ) -> Any:
        """
        执行脚本代码（同步）
        
        Args:
            code: Python 代码
            output_callback: 输出回调
            error_callback: 错误回调
            
        Returns:
            执行结果（最后一个表达式的值）
        """
        # 捕获标准输出
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        try:
            sys.stdout = stdout_capture
            sys.stderr = stderr_capture
            
            # 执行代码
            exec(compile(code, '<string>', 'exec'), self._globals, self._locals)
            
            # 获取输出
            output = stdout_capture.getvalue()
            error_output = stderr_capture.getvalue()
            
            if output and output_callback:
                output_callback(output)
            elif output:
                self.output_received.emit(output)
            
            if error_output and error_callback:
                error_callback(error_output)
            elif error_output:
                self.error_occurred.emit(error_output)
            
            return None
            
        except Exception as e:
            error_msg = ''.join(traceback.format_exception(type(e), e, e.__traceback__))
            if error_callback:
                error_callback(error_msg)
            else:
                self.error_occurred.emit(error_msg)
            return None
            
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr
    
    def execute_async(
        self,
        code: str,
        callback: Optional[Callable[[Any, Optional[Exception]], None]] = None
    ) -> None:
        """
        异步执行脚本
        
        Args:
            code: Python 代码
            callback: 完成回调 (result, error)
        """
        self._stop_event.clear()
        
        worker = ScriptWorker(code, self._globals.copy(), self._locals.copy(), self._stop_event)
        worker.output_received.connect(self.output_received.emit)
        worker.error_occurred.connect(self.error_occurred.emit)
        worker.finished.connect(lambda result: self.execution_finished.emit(result))
        
        if callback:
            worker.finished.connect(lambda result: callback(result, None))
            worker.error_occurred.connect(lambda err: callback(None, Exception(err)))
        
        self.execution_started.emit()
        self._execution_thread = worker
        worker.start()
    
    def stop_execution(self) -> None:
        """停止执行"""
        self._stop_event.set()
        if self._execution_thread and self._execution_thread.isRunning():
            # 注意：Python 的 exec 无法真正中断，这里只是设置标志
            logger.warning("脚本执行无法立即中断，请等待当前操作完成")
    
    def is_running(self) -> bool:
        """检查是否正在执行"""
        return (self._execution_thread is not None and 
                self._execution_thread.isRunning())
    
    def evaluate(self, expression: str) -> Any:
        """
        评估表达式
        
        Args:
            expression: Python 表达式
            
        Returns:
            表达式值
        """
        try:
            return eval(expression, self._globals, self._locals)
        except Exception as e:
            error_msg = f"评估表达式失败: {e}"
            self.error_occurred.emit(error_msg)
            return None


class ScriptWorker(QThread):
    """脚本执行工作线程"""
    
    output_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    finished = pyqtSignal(object)
    
    def __init__(
        self,
        code: str,
        globals_dict: Dict[str, Any],
        locals_dict: Dict[str, Any],
        stop_event: Event,
        parent=None
    ):
        """初始化工作线程"""
        super().__init__(parent)
        self._code = code
        self._globals = globals_dict
        self._locals = locals_dict
        self._stop_event = stop_event
    
    def run(self) -> None:
        """执行脚本"""
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        try:
            sys.stdout = stdout_capture
            sys.stderr = stderr_capture
            
            # 检查停止标志
            if self._stop_event.is_set():
                return
            
            # 执行代码
            exec(compile(self._code, '<string>', 'exec'), self._globals, self._locals)
            
            # 获取输出
            output = stdout_capture.getvalue()
            if output:
                self.output_received.emit(output)
            
            error_output = stderr_capture.getvalue()
            if error_output:
                self.error_occurred.emit(error_output)
            
            self.finished.emit(None)
            
        except Exception as e:
            error_msg = ''.join(traceback.format_exception(type(e), e, e.__traceback__))
            self.error_occurred.emit(error_msg)
            self.finished.emit(e)
            
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

