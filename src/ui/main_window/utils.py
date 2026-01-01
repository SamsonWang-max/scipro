"""
主窗口工具函数
Main Window Utilities
"""

from typing import Optional
from PyQt6.QtCore import QSettings, QPoint, QSize, QByteArray
from PyQt6.QtWidgets import QMainWindow


class WindowStateManager:
    """窗口状态管理器"""
    
    def __init__(self, settings_key: str = "MainWindow"):
        """
        初始化
        
        Args:
            settings_key: 设置键名
        """
        self._settings_key = settings_key
        self._settings = QSettings()
    
    def save_window_state(self, window: QMainWindow) -> None:
        """保存窗口状态"""
        settings = self._settings
        
        settings.beginGroup(self._settings_key)
        
        # 保存几何信息
        settings.setValue("geometry", window.saveGeometry())
        settings.setValue("windowState", window.saveState())
        
        # 保存最大化状态
        settings.setValue("maximized", window.isMaximized())
        
        # 保存位置和大小（非最大化时）
        if not window.isMaximized():
            settings.setValue("pos", window.pos())
            settings.setValue("size", window.size())
        
        settings.endGroup()
    
    def restore_window_state(self, window: QMainWindow) -> bool:
        """
        恢复窗口状态
        
        Returns:
            是否成功恢复
        """
        settings = self._settings
        
        settings.beginGroup(self._settings_key)
        
        # 恢复几何信息
        geometry = settings.value("geometry")
        window_state = settings.value("windowState")
        
        if geometry:
            window.restoreGeometry(geometry)
        if window_state:
            window.restoreState(window_state)
        
        # 恢复位置和大小
        pos = settings.value("pos")
        size = settings.value("size")
        
        if pos:
            window.move(pos)
        if size:
            window.resize(size)
        
        # 恢复最大化状态
        maximized = settings.value("maximized", False, type=bool)
        if maximized:
            window.showMaximized()
        
        settings.endGroup()
        
        return geometry is not None or pos is not None
    
    def clear_state(self) -> None:
        """清除保存的状态"""
        settings = self._settings
        settings.beginGroup(self._settings_key)
        settings.remove("")
        settings.endGroup()

