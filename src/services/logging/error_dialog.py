"""
错误对话框
Error Dialog

用户友好的错误提示界面
"""

from typing import Optional, Dict, Any
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QPushButton, QCheckBox, QGroupBox,
    QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon

from .error_handler import ErrorType

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ErrorDialog(QDialog):
    """错误对话框"""
    
    # 信号
    feedback_requested = pyqtSignal(dict)  # 错误信息
    
    def __init__(self, error_info: Dict[str, Any], parent=None):
        """
        初始化错误对话框
        
        Args:
            error_info: 错误信息字典
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._error_info = error_info
        self._dont_show_again = False
        
        self.setWindowTitle("错误")
        self.setMinimumSize(500, 400)
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 错误图标和消息
        header_layout = QHBoxLayout()
        
        # 图标（使用 QMessageBox 的图标）
        icon_label = QLabel(self)
        icon_label.setPixmap(QMessageBox.standardIcon(QMessageBox.Icon.Critical).scaled(48, 48))
        header_layout.addWidget(icon_label)
        
        # 消息
        message_layout = QVBoxLayout()
        
        error_type_label = QLabel(f"错误类型: {self._error_info['type'].value}", self)
        error_type_label.setStyleSheet("font-weight: bold; color: #d32f2f;")
        message_layout.addWidget(error_type_label)
        
        friendly_message = QLabel(self._error_info.get('friendly_message', self._error_info['message']), self)
        friendly_message.setWordWrap(True)
        message_layout.addWidget(friendly_message)
        
        header_layout.addLayout(message_layout, stretch=1)
        layout.addLayout(header_layout)
        
        # 详细信息（可展开）
        details_group = QGroupBox("详细信息", self)
        details_layout = QVBoxLayout()
        
        self._details_text = QTextEdit(self)
        self._details_text.setReadOnly(True)
        self._details_text.setMaximumHeight(200)
        
        # 构建详细信息
        details = []
        details.append(f"异常类型: {self._error_info.get('exception_type', 'Unknown')}")
        details.append(f"错误消息: {self._error_info.get('message', '')}")
        if self._error_info.get('module'):
            details.append(f"模块: {self._error_info.get('module')}")
        if self._error_info.get('line'):
            details.append(f"行号: {self._error_info.get('line')}")
        if self._error_info.get('traceback'):
            details.append("\n堆栈跟踪:")
            details.append(self._error_info['traceback'])
        
        self._details_text.setPlainText("\n".join(details))
        details_layout.addWidget(self._details_text)
        
        details_group.setLayout(details_layout)
        layout.addWidget(details_group)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        copy_btn = QPushButton("复制错误信息", self)
        copy_btn.clicked.connect(self._on_copy)
        button_layout.addWidget(copy_btn)
        
        feedback_btn = QPushButton("反馈", self)
        feedback_btn.clicked.connect(self._on_feedback)
        button_layout.addWidget(feedback_btn)
        
        button_layout.addStretch()
        
        # 不再显示选项
        self._dont_show_check = QCheckBox("不再显示此类错误", self)
        button_layout.addWidget(self._dont_show_check)
        
        # 确定按钮
        ok_btn = QPushButton("确定", self)
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)
        
        layout.addLayout(button_layout)
    
    def _on_copy(self) -> None:
        """复制错误信息"""
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        
        error_text = self._details_text.toPlainText()
        clipboard.setText(error_text)
        
        QMessageBox.information(self, "已复制", "错误信息已复制到剪贴板")
    
    def _on_feedback(self) -> None:
        """反馈"""
        self.feedback_requested.emit(self._error_info)
        QMessageBox.information(
            self,
            "感谢反馈",
            "您的反馈对我们很重要，我们会尽快处理。"
        )
    
    def get_dont_show_again(self) -> bool:
        """获取不再显示选项"""
        return self._dont_show_check.isChecked()

