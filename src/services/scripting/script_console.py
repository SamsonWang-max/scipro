"""
脚本控制台
Script Console

提供脚本执行的交互界面
"""

from typing import Optional, List, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QSplitter, QLabel, QLineEdit,
    QCompleter
)
from PyQt6.QtCore import QStringListModel
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QTextCharFormat, QColor

from .script_engine import ScriptEngine
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ScriptConsole(QWidget):
    """脚本控制台"""
    
    # 信号
    script_executed = pyqtSignal(str)  # 执行的代码
    
    def __init__(self, script_engine: Optional[ScriptEngine] = None, parent=None):
        """
        初始化脚本控制台
        
        Args:
            script_engine: 脚本引擎
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._script_engine = script_engine or ScriptEngine(self)
        self._history: List[str] = []
        self._history_index = -1
        
        self._init_ui()
        self._setup_autocomplete()
        
        # 连接信号
        self._script_engine.output_received.connect(self._on_output)
        self._script_engine.error_occurred.connect(self._on_error)
        self._script_engine.execution_finished.connect(self._on_execution_finished)
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 输入区域
        input_layout = QHBoxLayout()
        
        self._input_prompt = QLabel(">>>", self)
        self._input_prompt.setFixedWidth(30)
        input_layout.addWidget(self._input_prompt)
        
        self._input_edit = QLineEdit(self)
        self._input_edit.returnPressed.connect(self._on_execute)
        self._input_edit.setPlaceholderText("输入 Python 代码并按 Enter 执行...")
        input_layout.addWidget(self._input_edit)
        
        execute_btn = QPushButton("执行", self)
        execute_btn.clicked.connect(self._on_execute)
        input_layout.addWidget(execute_btn)
        
        stop_btn = QPushButton("停止", self)
        stop_btn.clicked.connect(self._on_stop)
        input_layout.addWidget(stop_btn)
        
        layout.addLayout(input_layout)
        
        # 输出区域
        self._output_text = QTextEdit(self)
        self._output_text.setReadOnly(True)
        self._output_text.setFont(QFont("Consolas", 10))
        layout.addWidget(self._output_text)
        
        # 状态栏
        status_layout = QHBoxLayout()
        
        self._status_label = QLabel("就绪", self)
        status_layout.addWidget(self._status_label)
        
        status_layout.addStretch()
        
        clear_btn = QPushButton("清空", self)
        clear_btn.clicked.connect(self._output_text.clear)
        status_layout.addWidget(clear_btn)
        
        layout.addLayout(status_layout)
        
        # 初始提示
        self._append_output("SciVis Pro 脚本控制台", "info")
        self._append_output("输入 Python 代码并执行", "info")
    
    def _setup_autocomplete(self) -> None:
        """设置自动补全"""
        # 预定义关键字和 API
        keywords = [
            "app", "project", "canvas", "data",
            "style", "render", "export",
            "np", "pd", "plt",
            "import", "from", "def", "class",
        ]
        
        completer = QCompleter(keywords, self)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        
        self._input_edit.setCompleter(completer)
    
    def _on_execute(self) -> None:
        """执行代码"""
        code = self._input_edit.text().strip()
        if not code:
            return
        
        # 添加到历史
        if not self._history or self._history[-1] != code:
            self._history.append(code)
        self._history_index = len(self._history)
        
        # 显示代码
        self._append_output(f">>> {code}", "input")
        
        # 清空输入
        self._input_edit.clear()
        
        # 执行
        self._status_label.setText("执行中...")
        self._script_engine.execute_async(code, self._on_execution_result)
        
        self.script_executed.emit(code)
    
    def _on_stop(self) -> None:
        """停止执行"""
        self._script_engine.stop_execution()
        self._status_label.setText("已停止")
        self._append_output("执行已停止", "warning")
    
    def _on_output(self, text: str) -> None:
        """处理输出"""
        self._append_output(text, "output")
    
    def _on_error(self, error: str) -> None:
        """处理错误"""
        self._append_output(error, "error")
    
    def _on_execution_finished(self, result: Any) -> None:
        """执行完成"""
        self._status_label.setText("就绪")
        if result is not None:
            self._append_output(f"结果: {result}", "info")
    
    def _on_execution_result(self, result: Any, error: Optional[Exception]) -> None:
        """执行结果回调"""
        self._status_label.setText("就绪")
        if error:
            self._append_output(f"错误: {error}", "error")
    
    def _append_output(self, text: str, output_type: str = "output") -> None:
        """
        追加输出
        
        Args:
            text: 文本内容
            output_type: 输出类型（input, output, error, info, warning）
        """
        # 设置颜色
        format_map = {
            "input": QColor(0, 128, 0),      # 绿色
            "output": QColor(0, 0, 0),       # 黑色
            "error": QColor(255, 0, 0),      # 红色
            "info": QColor(0, 0, 255),       # 蓝色
            "warning": QColor(255, 165, 0),  # 橙色
        }
        
        color = format_map.get(output_type, QColor(0, 0, 0))
        
        text_format = QTextCharFormat()
        text_format.setForeground(color)
        
        cursor = self._output_text.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.setCharFormat(text_format)
        cursor.insertText(text + "\n")
        
        # 滚动到底部
        self._output_text.ensureCursorVisible()
    
    def set_script_engine(self, engine: ScriptEngine) -> None:
        """设置脚本引擎"""
        self._script_engine = engine
        self._script_engine.output_received.connect(self._on_output)
        self._script_engine.error_occurred.connect(self._on_error)
        self._script_engine.execution_finished.connect(self._on_execution_finished)
    
    def execute_code(self, code: str) -> None:
        """
        执行代码（编程方式）
        
        Args:
            code: Python 代码
        """
        self._append_output(f">>> {code}", "input")
        self._script_engine.execute_async(code)

