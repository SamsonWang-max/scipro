"""
状态栏
Status Bar

实现应用程序状态栏
"""

from typing import Optional
from PyQt6.QtWidgets import QStatusBar, QLabel, QProgressBar, QWidget
from PyQt6.QtCore import Qt, pyqtSignal, QTimer

from src.utils.logger import get_logger

logger = get_logger(__name__)


class StatusBar(QStatusBar):
    """状态栏"""
    
    def __init__(self, parent=None):
        """初始化状态栏"""
        super().__init__(parent)
        
        # 状态标签
        self._status_label = QLabel("就绪", self)
        self.addWidget(self._status_label)
        
        # 进度条（默认隐藏）
        self._progress_bar = QProgressBar(self)
        self._progress_bar.setVisible(False)
        self._progress_bar.setMaximumWidth(200)
        self.addPermanentWidget(self._progress_bar)
        
        # 坐标标签
        self._coord_label = QLabel("", self)
        self._coord_label.setMinimumWidth(120)
        self.addPermanentWidget(self._coord_label)
        
        # 缩放标签
        self._zoom_label = QLabel("100%", self)
        self._zoom_label.setMinimumWidth(60)
        self.addPermanentWidget(self._zoom_label)
        
        # 工具提示标签
        self._tool_label = QLabel("", self)
        self._tool_label.setMinimumWidth(100)
        self.addPermanentWidget(self._tool_label)
        
        # 内存使用标签
        self._memory_label = QLabel("", self)
        self._memory_label.setMinimumWidth(100)
        self.addPermanentWidget(self._memory_label)
        
        # 内存监控定时器
        self._memory_timer = QTimer(self)
        self._memory_timer.timeout.connect(self._update_memory)
        self._memory_timer.start(2000)  # 每2秒更新一次
        self._update_memory()
    
    def set_message(self, message: str, timeout: int = 5000) -> None:
        """
        设置状态消息
        
        Args:
            message: 消息文本
            timeout: 超时时间（毫秒），0 表示永久显示
        """
        if timeout > 0:
            self.showMessage(message, timeout)
        else:
            self._status_label.setText(message)
    
    def set_coordinate(self, x: float, y: float) -> None:
        """
        设置鼠标坐标
        
        Args:
            x: X 坐标
            y: Y 坐标
        """
        self._coord_label.setText(f"({x:.1f}, {y:.1f})")
    
    def clear_coordinate(self) -> None:
        """清除坐标"""
        self._coord_label.setText("")
    
    def set_zoom(self, zoom_percent: float) -> None:
        """
        设置缩放比例
        
        Args:
            zoom_percent: 缩放百分比（100 表示 100%）
        """
        self._zoom_label.setText(f"{zoom_percent:.0f}%")
    
    def set_tool(self, tool_name: str) -> None:
        """
        设置当前工具
        
        Args:
            tool_name: 工具名称
        """
        self._tool_label.setText(f"工具: {tool_name}" if tool_name else "")
    
    def show_progress(self, minimum: int = 0, maximum: int = 100) -> None:
        """
        显示进度条
        
        Args:
            minimum: 最小值
            maximum: 最大值
        """
        self._progress_bar.setRange(minimum, maximum)
        self._progress_bar.setValue(0)
        self._progress_bar.setVisible(True)
    
    def set_progress(self, value: int) -> None:
        """
        设置进度值
        
        Args:
            value: 进度值
        """
        self._progress_bar.setValue(value)
    
    def hide_progress(self) -> None:
        """隐藏进度条"""
        self._progress_bar.setVisible(False)
    
    def _update_memory(self) -> None:
        """更新内存使用情况"""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            memory_mb = process.memory_info().rss / 1024 / 1024
            self._memory_label.setText(f"内存: {memory_mb:.1f} MB")
        except (ImportError, Exception):
            # psutil 不可用或出错，不显示内存信息
            self._memory_label.setText("")

