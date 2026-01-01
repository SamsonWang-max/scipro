"""
脚本编辑器
Script Editor

带语法高亮的脚本编辑器
"""

from typing import Optional, List, Dict
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QFileDialog, QComboBox, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal, QRegularExpression
from PyQt6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor

from .script_engine import ScriptEngine
from src.utils.logger import get_logger

logger = get_logger(__name__)


class PythonHighlighter(QSyntaxHighlighter):
    """Python 语法高亮器"""
    
    def __init__(self, parent=None):
        """初始化语法高亮器"""
        super().__init__(parent)
        
        # 定义格式
        self.keyword_format = QTextCharFormat()
        self.keyword_format.setForeground(QColor(0, 0, 255))  # 蓝色
        self.keyword_format.setFontWeight(700)
        
        self.string_format = QTextCharFormat()
        self.string_format.setForeground(QColor(0, 128, 0))  # 绿色
        
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor(128, 128, 128))  # 灰色
        self.comment_format.setFontItalic(True)
        
        self.number_format = QTextCharFormat()
        self.number_format.setForeground(QColor(255, 0, 0))  # 红色
        
        # Python 关键字
        self.keywords = [
            'and', 'as', 'assert', 'break', 'class', 'continue', 'def',
            'del', 'elif', 'else', 'except', 'exec', 'finally', 'for',
            'from', 'global', 'if', 'import', 'in', 'is', 'lambda',
            'not', 'or', 'pass', 'print', 'raise', 'return', 'try',
            'while', 'with', 'yield', 'True', 'False', 'None'
        ]
        
        # 构建关键字模式
        keyword_pattern = '\\b(' + '|'.join(self.keywords) + ')\\b'
        self.keyword_pattern = QRegularExpression(keyword_pattern)
    
    def highlightBlock(self, text: str) -> None:
        """高亮文本块"""
        # 高亮关键字
        expression = QRegularExpression('\\b(' + '|'.join(self.keywords) + ')\\b')
        iterator = expression.globalMatch(text)
        while iterator.hasNext():
            match = iterator.next()
            self.setFormat(match.capturedStart(), match.capturedLength(), self.keyword_format)
        
        # 高亮字符串
        string_patterns = [
            QRegularExpression(r'"[^"]*"'),  # 双引号字符串
            QRegularExpression(r"'[^']*'"),  # 单引号字符串
            QRegularExpression(r'"""[\s\S]*?"""'),  # 三引号字符串（多行）
        ]
        for pattern in string_patterns:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), self.string_format)
        
        # 高亮注释
        comment_pattern = QRegularExpression(r'#.*')
        iterator = comment_pattern.globalMatch(text)
        while iterator.hasNext():
            match = iterator.next()
            self.setFormat(match.capturedStart(), match.capturedLength(), self.comment_format)
        
        # 高亮数字
        number_pattern = QRegularExpression(r'\b\d+\.?\d*\b')
        iterator = number_pattern.globalMatch(text)
        while iterator.hasNext():
            match = iterator.next()
            self.setFormat(match.capturedStart(), match.capturedLength(), self.number_format)


class ScriptEditor(QWidget):
    """脚本编辑器"""
    
    # 信号
    script_saved = pyqtSignal(str)  # 文件路径
    script_changed = pyqtSignal()
    
    def __init__(self, script_engine: Optional[ScriptEngine] = None, parent=None):
        """
        初始化脚本编辑器
        
        Args:
            script_engine: 脚本引擎
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._script_engine = script_engine
        self._current_file: Optional[Path] = None
        self._snippets: Dict[str, str] = {}
        
        self._init_ui()
        self._load_snippets()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        # 文件操作
        new_btn = QPushButton("新建", self)
        new_btn.clicked.connect(self._on_new)
        toolbar_layout.addWidget(new_btn)
        
        open_btn = QPushButton("打开", self)
        open_btn.clicked.connect(self._on_open)
        toolbar_layout.addWidget(open_btn)
        
        save_btn = QPushButton("保存", self)
        save_btn.clicked.connect(self._on_save)
        toolbar_layout.addWidget(save_btn)
        
        save_as_btn = QPushButton("另存为", self)
        save_as_btn.clicked.connect(self._on_save_as)
        toolbar_layout.addWidget(save_as_btn)
        
        toolbar_layout.addWidget(QLabel("|", self))
        
        # 代码片段
        snippet_label = QLabel("代码片段:", self)
        toolbar_layout.addWidget(snippet_label)
        
        self._snippet_combo = QComboBox(self)
        self._snippet_combo.setEditable(False)
        self._snippet_combo.currentTextChanged.connect(self._on_insert_snippet)
        toolbar_layout.addWidget(self._snippet_combo)
        
        toolbar_layout.addStretch()
        
        # 执行按钮
        execute_btn = QPushButton("执行", self)
        execute_btn.clicked.connect(self._on_execute)
        toolbar_layout.addWidget(execute_btn)
        
        layout.addLayout(toolbar_layout)
        
        # 编辑器
        self._editor = QTextEdit(self)
        self._editor.setFont(QFont("Consolas", 10))
        self._editor.textChanged.connect(self._on_text_changed)
        
        # 添加语法高亮
        self._highlighter = PythonHighlighter(self._editor.document())
        
        layout.addWidget(self._editor)
        
        # 状态栏
        status_layout = QHBoxLayout()
        
        self._status_label = QLabel("就绪", self)
        status_layout.addWidget(self._status_label)
        
        status_layout.addStretch()
        
        layout.addLayout(status_layout)
    
    def _load_snippets(self) -> None:
        """加载代码片段"""
        snippets = {
            "导入模块": "import numpy as np\nimport pandas as pd\nimport matplotlib.pyplot as plt",
            "加载数据": "data = data_api.load_data(Path('file.csv'))",
            "创建图表": "chart_id = canvas_api.add_chart({'type': 'line', 'data': data})",
            "导出PDF": "export_api.export_pdf(Path('output.pdf'), width=6.0, height=4.5)",
        }
        
        self._snippets = snippets
        self._snippet_combo.addItems(snippets.keys())
    
    def _on_new(self) -> None:
        """新建脚本"""
        if self._check_save_changes():
            self._editor.clear()
            self._current_file = None
            self._status_label.setText("新建文件")
    
    def _on_open(self) -> None:
        """打开脚本"""
        if not self._check_save_changes():
            return
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "打开脚本", "", "Python 文件 (*.py);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self._editor.setPlainText(content)
                self._current_file = Path(file_path)
                self._status_label.setText(f"已打开: {self._current_file.name}")
            except Exception as e:
                logger.error(f"打开文件失败: {e}")
    
    def _on_save(self) -> None:
        """保存脚本"""
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as()
    
    def _on_save_as(self) -> None:
        """另存为"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存脚本", "", "Python 文件 (*.py);;所有文件 (*.*)"
        )
        
        if file_path:
            self._save_to_file(Path(file_path))
    
    def _save_to_file(self, file_path: Path) -> None:
        """保存到文件"""
        try:
            content = self._editor.toPlainText()
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self._current_file = file_path
            self._status_label.setText(f"已保存: {file_path.name}")
            self.script_saved.emit(str(file_path))
        except Exception as e:
            logger.error(f"保存文件失败: {e}")
    
    def _on_insert_snippet(self, snippet_name: str) -> None:
        """插入代码片段"""
        if snippet_name in self._snippets:
            snippet = self._snippets[snippet_name]
            cursor = self._editor.textCursor()
            cursor.insertText(snippet)
            self._snippet_combo.setCurrentIndex(0)  # 重置选择
    
    def _on_execute(self) -> None:
        """执行脚本"""
        code = self._editor.toPlainText()
        if code and self._script_engine:
            self._script_engine.execute_async(code)
            self._status_label.setText("执行中...")
    
    def _on_text_changed(self) -> None:
        """文本改变"""
        self.script_changed.emit()
        if self._current_file:
            self._status_label.setText(f"已修改: {self._current_file.name}")
    
    def _check_save_changes(self) -> bool:
        """检查是否需要保存"""
        # TODO: 实现未保存提示
        return True
    
    def get_code(self) -> str:
        """获取代码"""
        return self._editor.toPlainText()
    
    def set_code(self, code: str) -> None:
        """设置代码"""
        self._editor.setPlainText(code)
    
    def get_current_file(self) -> Optional[Path]:
        """获取当前文件"""
        return self._current_file
    
    def set_script_engine(self, engine: ScriptEngine) -> None:
        """设置脚本引擎"""
        self._script_engine = engine

