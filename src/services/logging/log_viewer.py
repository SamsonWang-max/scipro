"""
日志查看器
Log Viewer

日志面板 UI
"""

from typing import Optional, List
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QLineEdit, QComboBox, QLabel,
    QGroupBox, QFileDialog, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QTextCharFormat, QColor, QFont

from .logger import LoggingSystem, get_logging_system

from src.utils.logger import get_logger

logger = get_logger(__name__)


class LogViewer(QWidget):
    """日志查看器"""
    
    # 信号
    log_selected = pyqtSignal(dict)  # 日志条目
    
    def __init__(self, logging_system: Optional[LoggingSystem] = None, parent=None):
        """
        初始化日志查看器
        
        Args:
            logging_system: 日志系统
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._logging_system = logging_system or get_logging_system()
        self._logs: List[dict] = []
        self._filtered_logs: List[dict] = []
        
        self._init_ui()
        
        # 连接日志信号
        if self._logging_system:
            self._logging_system.log_message.connect(self._on_log_message)
        
        # 自动刷新定时器
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._refresh_from_file)
        self._refresh_timer.start(1000)  # 每秒刷新
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        # 级别过滤
        toolbar_layout.addWidget(QLabel("级别:", self))
        self._level_combo = QComboBox(self)
        self._level_combo.addItems(["全部", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
        self._level_combo.currentTextChanged.connect(self._on_filter_changed)
        toolbar_layout.addWidget(self._level_combo)
        
        # 关键词搜索
        toolbar_layout.addWidget(QLabel("搜索:", self))
        self._search_edit = QLineEdit(self)
        self._search_edit.setPlaceholderText("输入关键词...")
        self._search_edit.textChanged.connect(self._on_filter_changed)
        toolbar_layout.addWidget(self._search_edit)
        
        toolbar_layout.addStretch()
        
        # 实时更新选项
        self._auto_refresh = QCheckBox("实时更新", self)
        self._auto_refresh.setChecked(True)
        self._auto_refresh.toggled.connect(self._on_auto_refresh_toggled)
        toolbar_layout.addWidget(self._auto_refresh)
        
        # 清空按钮
        clear_btn = QPushButton("清空", self)
        clear_btn.clicked.connect(self._on_clear)
        toolbar_layout.addWidget(clear_btn)
        
        # 导出按钮
        export_btn = QPushButton("导出", self)
        export_btn.clicked.connect(self._on_export)
        toolbar_layout.addWidget(export_btn)
        
        layout.addLayout(toolbar_layout)
        
        # 日志显示区域
        self._log_text = QTextEdit(self)
        self._log_text.setReadOnly(True)
        self._log_text.setFont(QFont("Consolas", 9))
        self._log_text.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4;")
        layout.addWidget(self._log_text)
        
        # 状态栏
        status_layout = QHBoxLayout()
        
        self._status_label = QLabel("就绪", self)
        status_layout.addWidget(self._status_label)
        
        status_layout.addStretch()
        
        layout.addLayout(status_layout)
    
    def _on_log_message(self, log_entry: dict) -> None:
        """接收日志消息"""
        self._logs.append(log_entry)
        self._apply_filters()
        self._update_display()
    
    def _on_filter_changed(self) -> None:
        """过滤条件改变"""
        self._apply_filters()
        self._update_display()
    
    def _apply_filters(self) -> None:
        """应用过滤"""
        level_filter = self._level_combo.currentText()
        keyword = self._search_edit.text().lower()
        
        self._filtered_logs = []
        for log in self._logs:
            # 级别过滤
            if level_filter != "全部" and log["level"] != level_filter:
                continue
            
            # 关键词过滤
            if keyword:
                message_lower = log["message"].lower()
                module_lower = log.get("module", "").lower()
                if keyword not in message_lower and keyword not in module_lower:
                    continue
            
            self._filtered_logs.append(log)
    
    def _update_display(self) -> None:
        """更新显示"""
        self._log_text.clear()
        
        for log in self._filtered_logs:
            self._append_log(log)
        
        # 滚动到底部
        self._log_text.moveCursor(self._log_text.textCursor().MoveOperation.End)
        
        # 更新状态
        self._status_label.setText(f"显示 {len(self._filtered_logs)} / {len(self._logs)} 条日志")
    
    def _append_log(self, log_entry: dict) -> None:
        """追加日志"""
        # 设置颜色
        level_colors = {
            "DEBUG": QColor(128, 128, 128),
            "INFO": QColor(78, 201, 176),
            "WARNING": QColor(255, 193, 7),
            "ERROR": QColor(244, 67, 54),
            "CRITICAL": QColor(156, 39, 176),
        }
        
        color = level_colors.get(log_entry["level"], QColor(255, 255, 255))
        
        # 格式化日志
        from datetime import datetime
        time_str = datetime.fromtimestamp(log_entry["time"]).strftime("%Y-%m-%d %H:%M:%S")
        log_text = f"[{time_str}] [{log_entry['level']:8s}] {log_entry.get('module', '')}: {log_entry['message']}\n"
        
        # 添加文本
        text_format = QTextCharFormat()
        text_format.setForeground(color)
        
        cursor = self._log_text.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.setCharFormat(text_format)
        cursor.insertText(log_text)
    
    def _refresh_from_file(self) -> None:
        """从文件刷新（如果启用了文件日志）"""
        if not self._auto_refresh.isChecked():
            return
        
        if not self._logging_system:
            return
        
        config = self._logging_system.get_config()
        if not config.log_file_enabled or not config.log_file_path.exists():
            return
        
        # TODO: 实现文件读取和解析
        # 这里可以读取日志文件的最后 N 行并显示
    
    def _on_auto_refresh_toggled(self, enabled: bool) -> None:
        """自动刷新切换"""
        if enabled:
            self._refresh_timer.start(1000)
        else:
            self._refresh_timer.stop()
    
    def _on_clear(self) -> None:
        """清空日志"""
        self._logs.clear()
        self._filtered_logs.clear()
        self._log_text.clear()
        self._status_label.setText("已清空")
    
    def _on_export(self) -> None:
        """导出日志"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出日志", "", "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    for log in self._filtered_logs:
                        from datetime import datetime
                        time_str = datetime.fromtimestamp(log["time"]).strftime("%Y-%m-%d %H:%M:%S")
                        f.write(f"[{time_str}] [{log['level']:8s}] {log.get('module', '')}: {log['message']}\n")
                
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.information(self, "成功", f"日志已导出到: {file_path}")
            except Exception as e:
                logger.error(f"导出日志失败: {e}")

